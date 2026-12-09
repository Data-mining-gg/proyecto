# Paso 1. Ingesta

from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd

from .comun import Contexto, paso

COLS_COMUNES = [
    "fuente", "fuente_key", "id_transaccion_origen", "dia_relativo", "hora_del_dia", "hora_absoluta",
    "semana_relativa", "codigo_tipo", "cuenta_origen", "cuenta_destino", "cuenta_perfil", "monto",
    "es_fraude", "es_marcada_por_regla", "saldo_origen_antes", "saldo_origen_despues",
]


def tiempo(df: pd.DataFrame, segundos: pd.Series, desde_uno: bool) -> None:
    """Día, hora y semana relativos a partir de segundos desde el inicio de la fuente."""
    dia = segundos // 86400 + (1 if desde_uno else 0)
    df["dia_relativo"] = dia.astype("int64")
    df["hora_del_dia"] = ((segundos // 3600) % 24).astype("int64")
    df["hora_absoluta"] = ((df["dia_relativo"] - 1) * 24 + df["hora_del_dia"]).astype("int64")
    df["semana_relativa"] = ((df["dia_relativo"] - 1) // 7 + 1).astype("int64")


def huella(df: pd.DataFrame) -> pd.Series:
    """Id estable para ULB, que no trae id: hash de todos los valores de la fila."""
    vals = df.to_numpy(dtype="float64")
    return pd.Series([hashlib.md5(r.tobytes()).hexdigest()[:16] for r in vals], index=df.index)


def perfil_historico(df: pd.DataFrame) -> pd.DataFrame:
    """Para cada transacción, estadísticas de las transacciones ANTERIORES de su cuenta perfilada.

    Es lo mismo que calcula la vista vw_p1 del mart con ventanas
    (ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), pero en pandas para el EDA.
    """
    out = df[["fuente_key", "cuenta_perfil", "hora_absoluta", "id_transaccion_origen", "monto"]].copy()
    out["_orden"] = np.arange(len(out))
    con = out[out["cuenta_perfil"].notna()].sort_values(
        ["fuente_key", "cuenta_perfil", "hora_absoluta", "id_transaccion_origen"])
    g = con.groupby(["fuente_key", "cuenta_perfil"], sort=False)
    n = g.cumcount()
    s1 = g["monto"].cumsum() - con["monto"]
    s2 = (con["monto"] ** 2).groupby([con["fuente_key"], con["cuenta_perfil"]], sort=False).cumsum() - con["monto"] ** 2
    media = s1 / n.replace(0, np.nan)
    var = (s2 - n * media ** 2) / (n - 1).where(n > 1)
    desv = np.sqrt(var.clip(lower=0))
    claves = [con["fuente_key"], con["cuenta_perfil"]]
    maxp = g["monto"].cummax().groupby(claves, sort=False).shift()
    previa = g["hora_absoluta"].shift()
    res = pd.DataFrame({
        "n_previas": n.astype("int64"),
        "monto_medio_previo": media,
        "monto_desv_previo": desv,
        "z_monto": ((con["monto"] - media) / desv.where(desv > 0)),
        "supera_max_historico": (con["monto"] > maxp).where(maxp.notna()),
        "horas_desde_previa": con["hora_absoluta"] - previa,
        "sin_historial": n == 0,
    }, index=con.index)
    return res.reindex(df.index)


def leer_paysim(be) -> pd.DataFrame:
    p = be.leer_staging("paysim_muestra")
    p["fuente"], p["fuente_key"] = "PaySim", 1
    p["id_transaccion_origen"] = p["step"].astype(str) + "-" + p["nameOrig"] + "-" + p["nameDest"]
    tiempo(p, (p["step"] - 1) * 3600, desde_uno=True)
    p["codigo_tipo"] = p["type"]
    p["cuenta_origen"], p["cuenta_destino"], p["cuenta_perfil"] = p["nameOrig"], p["nameDest"], p["nameDest"]
    p["monto"] = p["amount"].astype(float)
    p["es_fraude"] = p["isFraud"].astype("int64")
    p["es_marcada_por_regla"] = p["isFlaggedFraud"].astype("Int64")
    p["saldo_origen_antes"], p["saldo_origen_despues"] = p["oldbalanceOrg"], p["newbalanceOrig"]
    return p


def leer_ieee(be) -> pd.DataFrame:
    t = be.leer_staging("ieee_transaction_muestra")
    i = be.leer_staging("ieee_identity_muestra")
    t["tiene_identity"] = t["TransactionID"].isin(i["TransactionID"])
    t = t.merge(i, on="TransactionID", how="left", validate="one_to_one").copy()
    t["fuente"], t["fuente_key"] = "IEEE-CIS", 2
    t["id_transaccion_origen"] = t["TransactionID"].astype("int64").astype(str)
    tiempo(t, t["TransactionDT"].astype("int64"), desde_uno=False)
    t["codigo_tipo"] = t["ProductCD"]
    addr = t["addr1"].astype("Int64").astype("string").fillna("NA")
    t["cuenta_origen"] = t["card1"].astype("int64").astype(str) + "-" + addr
    t["cuenta_destino"] = None
    t["cuenta_perfil"] = t["cuenta_origen"]
    t["monto"] = t["TransactionAmt"].astype(float)
    t["es_fraude"] = t["isFraud"].astype("int64")
    t["es_marcada_por_regla"] = pd.array([pd.NA] * len(t), dtype="Int64")
    t["saldo_origen_antes"] = t["saldo_origen_despues"] = np.nan
    return t


def leer_ulb(be) -> pd.DataFrame:
    u = be.leer_staging("ulb_creditcard")
    cols = ["Time"] + [f"V{k}" for k in range(1, 29)] + ["Amount", "Class"]
    u = u[cols].astype({"Time": float, "Amount": float})
    u["fuente"], u["fuente_key"] = "ULB", 3
    u["id_transaccion_origen"] = huella(u[cols])
    tiempo(u, u["Time"].astype("int64"), desde_uno=True)
    u["codigo_tipo"] = "TARJETA"
    u["cuenta_origen"] = u["cuenta_destino"] = u["cuenta_perfil"] = None
    u["monto"] = u["Amount"]
    u["es_fraude"] = u["Class"].astype("int64")
    u["es_marcada_por_regla"] = pd.array([pd.NA] * len(u), dtype="Int64")
    u["saldo_origen_antes"] = u["saldo_origen_despues"] = np.nan
    return u


def integrar(fuentes: dict[str, pd.DataFrame]) -> pd.DataFrame:
    comun = pd.concat([f[COLS_COMUNES] for f in fuentes.values()], ignore_index=True)
    for c in ("cuenta_origen", "cuenta_destino", "cuenta_perfil"):
        comun[c] = comun[c].astype("string")
    comun = pd.concat([comun, perfil_historico(comun)], axis=1)
    return comun


def correr(ctx: Contexto, be) -> None:
    with paso(ctx, "ingesta") as info:
        estado = be.asegurar_staging()
        fuentes = {"paysim": leer_paysim(be), "ieee": leer_ieee(be), "ulb": leer_ulb(be)}
        info["filas_entrada"] = sum(len(f) for f in fuentes.values())
        for nombre, df in fuentes.items():
            df["cuenta_destino"] = df["cuenta_destino"].astype("string")
            df["cuenta_origen"] = df["cuenta_origen"].astype("string")
            df["cuenta_perfil"] = df["cuenta_perfil"].astype("string")
            ctx.guardar(f"crudo_{nombre}", df)
        integrado = integrar(fuentes)
        ctx.guardar("crudo_integrado", integrado)
        info["filas_salida"] = len(integrado)
        info["detalle"] = {"staging": estado, **{k: len(v) for k, v in fuentes.items()}}
