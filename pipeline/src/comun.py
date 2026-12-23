"""Utilidades compartidas: configuración, registro por paso, tablas en markdown."""

from __future__ import annotations

import json
import logging
import time
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

RAIZ = Path(__file__).resolve().parents[1]  # carpeta pipeline/

log = logging.getLogger("pipeline")


@dataclass
class Contexto:
    cfg: dict
    perfil: str
    backend: str
    registro_pasos: list = field(default_factory=list)
    seccion: str = "salidas"   # sección del config con las rutas del sitio (E2: salidas, E3: modelado)

    def para(self, seccion: str) -> "Contexto":
        """Mismo contexto (y mismo registro de pasos) pero escribiendo en las carpetas de otra entrega."""
        return replace(self, seccion=seccion)

    # rutas -----------------------------------------------------------------
    def ruta(self, rel: str) -> Path:
        return (RAIZ / rel).resolve()

    @property
    def salidas(self) -> Path:
        p = self.ruta(self.cfg["salidas"]["dir"]) / self.perfil
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def resultados(self) -> Path:
        # solo el perfil completo escribe en las páginas del sitio
        base = self.ruta(self.cfg[self.seccion]["resultados"])
        p = base if self.perfil == "completo" else self.salidas / self._sub("resultados")
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def img(self) -> Path:
        base = self.ruta(self.cfg[self.seccion]["img"])
        p = base if self.perfil == "completo" else self.salidas / self._sub("img")
        p.mkdir(parents=True, exist_ok=True)
        return p

    def _sub(self, nombre: str) -> str:
        return nombre if self.seccion == "salidas" else f"{nombre}_{self.seccion}"

    @property
    def staging(self) -> dict:
        return self.cfg["perfiles"][self.perfil]

    def archivo_staging(self, clave: str) -> Path:
        return self.ruta(self.staging["staging_dir"]) / self.staging[clave]

    # intermedios -----------------------------------------------------------
    def guardar(self, nombre: str, df: pd.DataFrame) -> None:
        df.to_parquet(self.salidas / f"{nombre}.parquet", index=False)

    def cargar(self, nombre: str) -> pd.DataFrame:
        p = self.salidas / f"{nombre}.parquet"
        if not p.exists():
            raise FileNotFoundError(f"Falta {p.name}: corre antes el paso que lo genera")
        return pd.read_parquet(p)


def cargar_config(ruta: Path) -> dict:
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f)


@contextmanager
def paso(ctx: Contexto, nombre: str):
    """Registra filas de entrada/salida y duración de cada paso."""
    info = {"paso": nombre, "filas_entrada": None, "filas_salida": None}
    log.info("== Paso: %s", nombre)
    t0 = time.time()
    yield info
    info["segundos"] = round(time.time() - t0, 1)
    ctx.registro_pasos.append(info)
    log.info("   %s: entrada=%s salida=%s (%.1f s)", nombre, info["filas_entrada"],
             info["filas_salida"], info["segundos"])


def guardar_registro_pasos(ctx: Contexto) -> None:
    ruta = ctx.salidas / "registro_pasos.json"
    previos = json.loads(ruta.read_text()) if ruta.exists() else []
    nombres = {p["paso"] for p in ctx.registro_pasos}
    combinados = [p for p in previos if p["paso"] not in nombres] + ctx.registro_pasos
    ruta.write_text(json.dumps(combinados, indent=2, ensure_ascii=False, default=str))
    # cada entrega publica solo sus pasos: E2 (sección salidas) y E3 (sección modelado)
    e3 = {"reglas", "clasificacion"}
    for c, filtro in ((ctx.para("salidas"), lambda p: p["paso"] not in e3), (ctx.para("modelado"), lambda p: p["paso"] in e3)):
        filas = [p for p in combinados if filtro(p)]
        if filas:
            escribir_md(c, "registro_pasos", pd.DataFrame(filas))


# formato -------------------------------------------------------------------
def fmt(x, dec: int = 3) -> str:
    if x is None or x is pd.NA or (isinstance(x, float) and np.isnan(x)):
        return "—"
    if isinstance(x, (bool, np.bool_)):
        return "sí" if x else "no"
    if isinstance(x, (int, np.integer)) and not isinstance(x, (bool, np.bool_)):
        return f"{x:,}"
    if isinstance(x, (float, np.floating)):
        if x == int(x) and abs(x) < 1e15 and dec == 0:
            return f"{int(x):,}"
        ax = abs(x)
        if ax != 0 and (ax < 10 ** -dec or ax >= 1e9):
            return f"{x:.{dec}e}"
        if ax >= 1000:
            return f"{x:,.{min(dec, 2)}f}"
        return f"{x:.{dec}f}"
    return str(x).replace("|", "\\|")


def enteros(df: pd.DataFrame) -> pd.DataFrame:
    """Columnas float cuyos valores son todos enteros (conteos que vienen de SQL) pasan a Int64."""
    df = df.copy()
    for c in df.columns:
        s = df[c]
        if pd.api.types.is_float_dtype(s) and s.notna().any() and (s.dropna() % 1 == 0).all() and s.abs().max() < 1e15:
            df[c] = s.astype("Int64")
    return df


def tabla_md(df: pd.DataFrame, dec: int = 3) -> str:
    df = enteros(df)
    cols = [str(c) for c in df.columns]
    filas = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        filas.append("| " + " | ".join(fmt(v, dec) for v in r.values) + " |")
    return "\n".join(filas) + "\n"


def escribir_md(ctx: Contexto, nombre: str, df: pd.DataFrame, dec: int = 3) -> None:
    (ctx.resultados / f"{nombre}.md").write_text(tabla_md(df, dec), encoding="utf-8")
    df.to_csv(ctx.resultados / f"{nombre}.csv", index=False)


def escribir_json(ctx: Contexto, nombre: str, datos: dict) -> None:
    (ctx.resultados / f"{nombre}.json").write_text(
        json.dumps(datos, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
