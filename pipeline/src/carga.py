# Paso 8. Carga

from __future__ import annotations

import datetime as dt
import logging
import re

import numpy as np
import pandas as pd

from .backend import leer_sql, sentencias
from .comun import Contexto, escribir_md, paso

log = logging.getLogger("pipeline")


def dim_fuente(cfg: dict) -> pd.DataFrame:
    hoy = dt.date.today()
    filas = [{**{k: f[k] for k in ("fuente_key", "nombre_fuente", "propietario", "url_origen", "licencia",
                                   "es_sintetica", "moneda", "dominio")}, "fecha_carga": hoy} for f in cfg["fuentes"]]
    filas.append({"fuente_key": 0, "nombre_fuente": "(sin fuente)", "propietario": None, "url_origen": None,
                  "licencia": None, "es_sintetica": None, "moneda": None, "dominio": None, "fecha_carga": hoy})
    return pd.DataFrame(filas)


def dim_fecha(dias_max: int) -> pd.DataFrame:
    dia, hora = np.meshgrid(np.arange(1, dias_max + 1), np.arange(24), indexing="ij")
    d = pd.DataFrame({"dia_relativo": dia.ravel(), "hora_del_dia": hora.ravel()})
    d.insert(0, "fecha_key", d.dia_relativo * 100 + d.hora_del_dia)
    d["hora_absoluta"] = (d.dia_relativo - 1) * 24 + d.hora_del_dia
    d["semana_relativa"] = (d.dia_relativo - 1) // 7 + 1
    d["franja_horaria"] = pd.cut(d.hora_del_dia, [-1, 5, 11, 17, 23],
                                 labels=["madrugada", "manana", "tarde", "noche"]).astype(str)
    d["es_nocturna"] = d.hora_del_dia <= 5
    return d


def dim_tipo(cfg: dict) -> pd.DataFrame:
    claves = {f["nombre_fuente"]: f["fuente_key"] for f in cfg["fuentes"]}
    filas, k = [], 1
    for fuente, codigos in cfg["tipos"].items():
        for codigo, (cat, canal) in codigos.items():
            filas.append({"tipo_key": k, "fuente_key": claves[fuente], "codigo_original": codigo,
                          "categoria_conformada": cat, "canal": canal})
            k += 1
    return pd.DataFrame(filas)


def dim_cuenta(d: pd.DataFrame) -> pd.DataFrame:
    """SCD2: una versión por (cuenta, semana con actividad). El perfil de la versión de la semana w
    se calcula con las transacciones de la cuenta en su rol perfilado ANTES de la semana w."""
    con = d[d.fuente_key != 3]
    # actividad en cualquier rol
    act = pd.concat([
        con[["fuente_key", "cuenta_origen", "semana_relativa", "dia_relativo"]].rename(columns={"cuenta_origen": "cuenta"}),
        con[["fuente_key", "cuenta_destino", "semana_relativa", "dia_relativo"]].rename(columns={"cuenta_destino": "cuenta"}),
    ]).dropna(subset=["cuenta"])
    versiones = act.groupby(["fuente_key", "cuenta", "semana_relativa"]).size().rename("n").reset_index()
    primer = act.groupby(["fuente_key", "cuenta"]).dia_relativo.min().rename("primer_dia_actividad")
    # perfil por semana en el rol perfilado (destino en PaySim, tarjeta en IEEE-CIS)
    perf = con.assign(monto2=con.monto ** 2).groupby(["fuente_key", "cuenta_perfil", "semana_relativa"]).agg(
        n=("monto", "size"), s=("monto", "sum"), s2=("monto2", "sum"), mx=("monto", "max")
    ).reset_index().rename(columns={"cuenta_perfil": "cuenta"})
    v = versiones.drop(columns="n").merge(perf, on=["fuente_key", "cuenta", "semana_relativa"], how="left").fillna(
        {"n": 0, "s": 0.0, "s2": 0.0})
    v = v.sort_values(["fuente_key", "cuenta", "semana_relativa"]).reset_index(drop=True)
    g = v.groupby(["fuente_key", "cuenta"], sort=False)
    # acumulado ANTES de la semana: suma acumulada menos la semana actual
    n_prev = g.n.cumsum() - v.n
    s_prev = g.s.cumsum() - v.s
    s2_prev = g.s2.cumsum() - v.s2
    mx_prev = g.mx.cummax().groupby([v.fuente_key, v.cuenta], sort=False).shift()
    media = s_prev / n_prev.replace(0, np.nan)
    var = (s2_prev - n_prev * media ** 2) / (n_prev - 1).where(n_prev > 1)
    dias_max = con.groupby("fuente_key").dia_relativo.max()
    sig = g.semana_relativa.shift(-1)
    out = pd.DataFrame({
        "fuente_key": v.fuente_key.astype("int64"),
        "id_cuenta_natural": v.cuenta.astype(str),
        "tipo_cuenta": np.where(v.fuente_key == 2, "TARJETA",
                                np.where(v.cuenta.str.startswith("M"), "COMERCIO", "CLIENTE")),
        "primer_dia_actividad": v.set_index(["fuente_key", "cuenta"]).index.map(primer).astype("int64"),
        "perfil_num_transacciones": n_prev.astype("int64"),
        "perfil_monto_medio": media,
        "perfil_monto_desv": np.sqrt(var.clip(lower=0)),
        "perfil_monto_max": mx_prev,
        "valido_desde_dia": ((v.semana_relativa - 1) * 7 + 1).astype("int64"),
        "valido_hasta_dia": np.where(sig.isna(), v.fuente_key.map(dias_max), (sig - 1) * 7).astype("int64"),
        "es_version_actual": sig.isna().to_numpy(),
        "semana_relativa": v.semana_relativa.astype("int64"),
    })
    out.insert(0, "cuenta_key", np.arange(1, len(out) + 1, dtype="int64"))
    desconocida = pd.DataFrame([{"cuenta_key": 0, "fuente_key": 0, "id_cuenta_natural": "DESCONOCIDA",
                                 "tipo_cuenta": "DESCONOCIDA", "primer_dia_actividad": None, "perfil_num_transacciones": None,
                                 "perfil_monto_medio": None, "perfil_monto_desv": None, "perfil_monto_max": None,
                                 "valido_desde_dia": None, "valido_hasta_dia": None, "es_version_actual": True,
                                 "semana_relativa": None}])
    return pd.concat([desconocida, out], ignore_index=True)


def hechos(d: pd.DataFrame, tipos: pd.DataFrame, cuentas: pd.DataFrame) -> pd.DataFrame:
    t = tipos[["tipo_key", "fuente_key", "codigo_original"]].rename(columns={"codigo_original": "codigo_tipo"})
    h = d.merge(t, on=["fuente_key", "codigo_tipo"], how="left", validate="many_to_one")
    llave = cuentas[cuentas.cuenta_key != 0][["cuenta_key", "fuente_key", "id_cuenta_natural", "semana_relativa"]]
    for rol in ("origen", "destino"):
        h = h.merge(llave.rename(columns={"id_cuenta_natural": f"cuenta_{rol}", "cuenta_key": f"cuenta_{rol}_key"}),
                    on=["fuente_key", f"cuenta_{rol}", "semana_relativa"], how="left", validate="many_to_one")
        h[f"cuenta_{rol}_key"] = h[f"cuenta_{rol}_key"].fillna(0).astype("int64")
    return pd.DataFrame({
        "id_transaccion_origen": h.id_transaccion_origen.astype(str),
        "fuente_key": h.fuente_key.astype("int64"),
        "fecha_key": (h.dia_relativo * 100 + h.hora_del_dia).astype("int64"),
        "tipo_key": h.tipo_key.astype("int64"),
        "cuenta_origen_key": h.cuenta_origen_key, "cuenta_destino_key": h.cuenta_destino_key,
        "num_transacciones": np.ones(len(h), dtype="int64"),
        "monto": h.monto.astype(float), "es_fraude": h.es_fraude.astype("int64"),
        "es_marcada_por_regla": h.es_marcada_por_regla.astype("Int64"),
        "saldo_origen_antes": h.saldo_origen_antes.astype(float), "saldo_origen_despues": h.saldo_origen_despues.astype(float),
    })


def bloques_resultado(texto: str) -> list[tuple[str, str]]:
    out = []
    for bloque in texto.split(";"):
        m = re.search(r"--\s*resultado:\s*(\w+)", bloque)
        sql = "\n".join(l for l in bloque.splitlines() if not l.strip().startswith("--")).strip()
        if m and sql:
            out.append((m.group(1), sql))
    return out


def correr(ctx: Contexto, be) -> None:
    cfg = ctx.cfg
    dw, mart = "fraude_dw", "fraude_mart"
    with paso(ctx, "carga") as info:
        d = ctx.cargar("limpio_integrado")
        info["filas_entrada"] = len(d)
        fuentes, tipos = dim_fuente(cfg), dim_tipo(cfg)
        fechas = dim_fecha(int(d.dia_relativo.max()))
        cuentas = dim_cuenta(d)
        fact = hechos(d, tipos, cuentas)
        assert fact.groupby("fuente_key").id_transaccion_origen.apply(lambda s: s.is_unique).all(), "grano no único"
        assert fact.notna()[["fecha_key", "tipo_key", "cuenta_origen_key", "cuenta_destino_key"]].all().all()

        # control: la llave de la versión coincide con lo que calculó limpieza
        if ctx.backend == "bigquery":
            be.ejecutar(leer_sql(ctx.ruta("../entregas/E1_arquitectura_dw/sql/00_datasets.sql")))
        be.ejecutar(leer_sql(ctx.ruta(cfg["sql"]["ddl"])))
        cargas = {"dim_fuente": fuentes, "dim_fecha": fechas, "dim_tipo_transaccion": tipos,
                  "dim_cuenta": cuentas.drop(columns="semana_relativa"), "hechos_transaccion": fact}
        for tabla, df in cargas.items():
            be.cargar_tabla(f"{dw}.{tabla}", df)
            log.info("   %s.%s: %s filas", dw, tabla, f"{len(df):,}")
        for f in ("paysim", "ieee", "ulb"):
            red = ctx.cargar(f"reducido_{f}").drop(columns=["particion"]).copy()
            for c in red.columns:
                if red[c].dtype == object or str(red[c].dtype) == "string":
                    red[c] = red[c].astype(str)
            be.cargar_tabla(f"{dw}.caracteristicas_{f}", red, crear=True)
            log.info("   %s.caracteristicas_%s: %s filas, %s columnas", dw, f, f"{len(red):,}", red.shape[1])

        # validaciones
        val = be.consultar(leer_sql(ctx.ruta(cfg["sql"]["validaciones"])))
        val["cumple"] = np.where(val.esperado < 0, True, val.valor == val.esperado)
        val["esperado"] = val.esperado.map(lambda x: "informativo" if x < 0 else str(x))
        escribir_md(ctx, "carga_validaciones", val)
        assert val.cumple.all(), "validaciones fallidas:\n" + val[~val.cumple].to_string()
        filas_esperadas = len(d)
        assert int(val.loc[val.validacion == "filas en hechos_transaccion", "valor"].iloc[0]) == filas_esperadas

        # vistas del mart y sus resultados
        be.ejecutar(leer_sql(ctx.ruta(cfg["sql"]["mart"])))
        for nombre, sql in bloques_resultado(leer_sql(ctx.ruta(cfg["sql"]["resultados_mart"]))):
            r = be.consultar(sql)
            escribir_md(ctx, nombre, r, dec=4)
            log.info("   %s: %s filas", nombre, len(r))

        # control cruzado: n_previas de la vista P1 (SQL) contra el perfil calculado en pandas
        chk = be.consultar("""SELECT fuente_key, SUM(n_previas) AS suma_n_previas, COUNT(*) AS filas
                              FROM fraude_mart.vw_p1_desviacion_vs_historial GROUP BY fuente_key ORDER BY fuente_key""")
        py = d[d.cuenta_perfil.notna()].groupby("fuente_key").n_previas.agg(["sum", "size"]).reset_index()
        chk = chk.merge(py, on="fuente_key")
        chk["coincide"] = (chk.suma_n_previas == chk["sum"]) & (chk.filas == chk["size"])
        escribir_md(ctx, "carga_control_p1", chk.rename(columns={"sum": "suma_pandas", "size": "filas_pandas"}))
        assert chk.coincide.all(), "la vista P1 no coincide con el perfil de pandas"
        info["filas_salida"] = len(fact)
        info["detalle"] = {k: len(v) for k, v in cargas.items()}
