"""Dos backends con la misma interfaz: BigQuery (el real) y DuckDB (para probar sin credenciales).

El SQL se escribe una sola vez BigQuery. En local se traduce a DuckDB con sqlglot.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

import pandas as pd

log = logging.getLogger("pipeline")

STAGING = {
    "paysim_muestra": "paysim",
    "ieee_transaction_muestra": "ieee_transaction",
    "ieee_identity_muestra": "ieee_identity",
    "ulb_creditcard": "ulb",
}


def sentencias(texto: str) -> list[str]:
    """Parte un script SQL en sentencias (quita comentarios de línea)."""
    sin_coment = "\n".join(l for l in texto.splitlines() if not l.strip().startswith("--"))
    return [s.strip() for s in sin_coment.split(";") if s.strip()]


def leer_sql(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


class BackendLocal:
    nombre = "local"

    def __init__(self, ctx):
        import duckdb

        self.ctx = ctx
        ruta = ctx.salidas / Path(ctx.cfg["local"]["duckdb"]).name
        self.con = duckdb.connect(str(ruta))
        self.con.execute(f"SET threads = {int(ctx.cfg['local'].get('hilos', 4))}")
        self.con.execute(f"SET memory_limit = '{ctx.cfg['local'].get('memoria', '4GB')}'")
        for esquema in ("fraude_staging", "fraude_dw", "fraude_mart"):
            self.con.execute(f"CREATE SCHEMA IF NOT EXISTS {esquema}")

    # staging ---------------------------------------------------------------
    def asegurar_staging(self) -> dict:
        faltan = [c for c in STAGING.values() if not self.ctx.archivo_staging(c).exists()]
        if faltan:
            raise FileNotFoundError(
                "Faltan archivos de staging: " + ", ".join(str(self.ctx.archivo_staging(c)) for c in faltan)
                + ". Con el perfil 'completo' hay que generarlos (ver pipeline/README.md).")
        return {t: "archivo local" for t in STAGING}

    def leer_staging(self, tabla: str, columnas: list[str] | None = None) -> pd.DataFrame:
        ruta = self.ctx.archivo_staging(STAGING[tabla])
        return pd.read_csv(ruta, usecols=columnas, low_memory=False)

    # sql -------------------------------------------------------------------
    def _traducir(self, sql: str) -> str:
        import sqlglot

        # OPTIONS(...) y llaves NOT ENFORCED no existen en DuckDB
        sql = re.sub(r"OPTIONS\s*\((?:[^()]|\([^()]*\))*\)", "", sql, flags=re.S)
        sql = re.sub(r",\s*PRIMARY KEY\s*\([^)]*\)\s*NOT ENFORCED", "", sql)
        sql = re.sub(r",\s*FOREIGN KEY\s*\([^)]*\)\s*REFERENCES\s+[\w.]+\s*\([^)]*\)\s*NOT ENFORCED", "", sql)
        return sqlglot.transpile(sql, read="bigquery", write="duckdb")[0]

    def ejecutar(self, sql: str) -> None:
        for s in sentencias(sql):
            if s.upper().startswith("CREATE SCHEMA"):
                continue
            self.con.execute(self._traducir(s))

    def consultar(self, sql: str) -> pd.DataFrame:
        return self.con.execute(self._traducir(sql)).df()

    def cargar_tabla(self, tabla: str, df: pd.DataFrame, crear: bool = False) -> None:
        """Si crear=False la tabla ya existe (DDL) y se agregan las filas en su orden de columnas."""
        self.con.register("_df", df)
        if crear:
            self.con.execute(f"CREATE OR REPLACE TABLE {tabla} AS SELECT * FROM _df")
        else:
            cols = [r[0] for r in self.con.execute(f"DESCRIBE {tabla}").fetchall()]
            self.con.execute(f"INSERT INTO {tabla} SELECT {', '.join(cols)} FROM _df")
        self.con.unregister("_df")

    def cerrar(self):
        self.con.close()


class BackendBigQuery:
    nombre = "bigquery"

    def __init__(self, ctx):
        from google.cloud import bigquery

        self.bq = bigquery
        self.ctx = ctx
        c = ctx.cfg["bigquery"]
        self.client = bigquery.Client(project=c["proyecto"], location=c["ubicacion"])
        self.c = c
        log.info("   BigQuery: proyecto %s", self.client.project)

    def _existe(self, tabla: str) -> bool:
        from google.api_core.exceptions import NotFound

        try:
            self.client.get_table(tabla)
            return True
        except NotFound:
            return False

    def asegurar_staging(self) -> dict:
        """Si una tabla de staging no existe (el sandbox borra tablas a los 60 días), la vuelve a cargar
        desde el CSV de staging sin modificar ningún valor."""
        estado = {}
        self.ejecutar(leer_sql(self.ctx.ruta("../entregas/E1_arquitectura_dw/sql/00_datasets.sql")))
        for tabla, clave in STAGING.items():
            destino = f"{self.c['staging']}.{tabla}"
            if self._existe(destino):
                estado[tabla] = "ya existía"
                continue
            if tabla == "ulb_creditcard":
                self.ejecutar(leer_sql(self.ctx.ruta("../entregas/E1_arquitectura_dw/sql/01_staging.sql")))
            else:
                ruta = self.ctx.archivo_staging(clave)
                if not ruta.exists():
                    raise FileNotFoundError(f"{destino} no existe y tampoco {ruta}; ver pipeline/README.md")
                cfg = self.bq.LoadJobConfig(source_format=self.bq.SourceFormat.CSV, skip_leading_rows=1,
                                            autodetect=True, write_disposition="WRITE_TRUNCATE")
                with open(ruta, "rb") as f:
                    self.client.load_table_from_file(f, destino, job_config=cfg).result()
            estado[tabla] = "recargada"
            log.info("   staging %s recargada", destino)
        return estado

    def leer_staging(self, tabla: str, columnas: list[str] | None = None) -> pd.DataFrame:
        cols = ", ".join(f"`{c}`" for c in columnas) if columnas else "*"
        return self.client.query(f"SELECT {cols} FROM `{self.c['staging']}.{tabla}`").to_dataframe()

    def ejecutar(self, sql: str) -> None:
        for s in sentencias(sql):
            self.client.query(s).result()

    def consultar(self, sql: str) -> pd.DataFrame:
        return self.client.query(sql).to_dataframe()

    def cargar_tabla(self, tabla: str, df: pd.DataFrame, crear: bool = False) -> None:
        if crear:
            cfg = self.bq.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
        else:  # la tabla la creó el DDL (CREATE OR REPLACE), se respeta su esquema
            esquema = self.client.get_table(tabla).schema
            df = df[[c.name for c in esquema]]
            cfg = self.bq.LoadJobConfig(write_disposition="WRITE_APPEND", schema=esquema)
        self.client.load_table_from_dataframe(df, tabla, job_config=cfg).result()

    def cerrar(self):
        self.client.close()


def crear_backend(ctx):
    return BackendBigQuery(ctx) if ctx.backend == "bigquery" else BackendLocal(ctx)
