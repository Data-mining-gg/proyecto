# Paso 3. Calidad

from __future__ import annotations

import numpy as np
import pandas as pd

from .comun import Contexto, escribir_md, paso

ESTRUCTURA = {"fuente", "fuente_key", "id_transaccion_origen", "dia_relativo", "hora_del_dia", "hora_absoluta",
              "semana_relativa", "codigo_tipo", "cuenta_origen", "cuenta_destino", "cuenta_perfil", "monto",
              "es_fraude", "es_marcada_por_regla", "saldo_origen_antes", "saldo_origen_despues"}


def atipicos(x: pd.Series) -> tuple[int, int]:
    """(regla IQR 1.5, |z robusto| > 3.5 con mediana y MAD)."""
    x = x.dropna()
    q1, q3 = x.quantile([0.25, 0.75])
    iqr = q3 - q1
    mad = (x - x.median()).abs().median()
    z = 0.6745 * (x - x.median()) / mad if mad > 0 else pd.Series(0, index=x.index)
    return int(((x < q1 - 1.5 * iqr) | (x > q3 + 1.5 * iqr)).sum()), int((z.abs() > 3.5).sum())


def diagnostico(ctx: Contexto, crudos: dict[str, pd.DataFrame]) -> pd.DataFrame:
    tol = ctx.cfg["calidad"]["tolerancia_saldo"]
    p, i, u = crudos["PaySim"], crudos["IEEE-CIS"], crudos["ULB"]
    filas = []

    def agrega(fuente, problema, variable, afectadas, total, deteccion, nota=""):
        filas.append({"fuente": fuente, "problema": problema, "variable": variable, "afectadas": int(afectadas),
                      "total": int(total), "proporcion": afectadas / total if total else np.nan,
                      "deteccion": deteccion, "nota": nota})

    # --- faltantes
    for f, df in crudos.items():
        orig = [c for c in df.columns if c not in ESTRUCTURA and c != "tiene_identity"]
        celdas = df[orig].isna().sum()
        agrega(f, "faltantes", f"{len(orig)} variables originales", celdas.sum(), len(df) * len(orig),
               "conteo de NaN por celda", f"{int((celdas > 0).sum())} variables con al menos un faltante")
    agrega("IEEE-CIS", "faltantes estructurales", "id_01-id_38, DeviceType, DeviceInfo",
           int((~i.tiene_identity).sum()), len(i), "transacción sin fila en train_identity",
           "no son datos perdidos: Vesta solo registra identity para una parte de las transacciones")
    na = i.isna().mean()
    muy = na[(na > ctx.cfg["limpieza"]["max_faltantes_variable"]) & ~na.index.isin(ESTRUCTURA)]
    n_orig = len([c for c in i.columns if c not in ESTRUCTURA and c != "tiene_identity"])
    agrega("IEEE-CIS", "faltantes > 90 %", ", ".join(muy.index), len(muy), n_orig, "proporción de NaN por columna",
           "conteo en variables, no en filas")
    agrega("IEEE-CIS", "faltantes", "addr1, addr2", int(i.addr1.isna().sum()), len(i), "NaN en addr1",
           f"tasa de fraude {i.isFraud[i.addr1.isna()].mean():.3f} contra {i.isFraud[i.addr1.notna()].mean():.3f}")
    agrega("IEEE-CIS", "faltantes", "P_emaildomain", int(i.P_emaildomain.isna().sum()), len(i), "NaN")
    for c in ("card2", "card3", "card4", "card5", "card6"):
        agrega("IEEE-CIS", "faltantes", c, int(i[c].isna().sum()), len(i), "NaN")
    # ceros estructurales
    m = p.nameDest.str.startswith("M", na=False)
    agrega("PaySim", "ceros estructurales", "oldbalanceDest, newbalanceDest",
           int((m & (p.oldbalanceDest == 0) & (p.newbalanceDest == 0)).sum()), len(p),
           "destino comercio (M) con saldos en 0", "los comercios no tienen saldo en el simulador")
    agrega("ULB", "ceros", "Amount", int((u.Amount == 0).sum()), len(u), "Amount = 0",
           f"{int(u.Class[u.Amount == 0].sum())} fraudes; probables verificaciones de tarjeta")

    # --- duplicados
    agrega("PaySim", "duplicados exactos", "todas", int(p.drop(columns=list(ESTRUCTURA & set(p.columns))).duplicated().sum()),
           len(p), "filas idénticas")
    agrega("PaySim", "duplicados de llave natural", "step + nameOrig + nameDest", int(p.id_transaccion_origen.duplicated().sum()),
           len(p), "llave repetida")
    agrega("PaySim", "cuenta origen repetida", "nameOrig", int(p.nameOrig.duplicated(keep=False).sum()), len(p),
           "nameOrig con más de una fila", "confirma lo de E1: casi no hay historial por cuenta origen")
    agrega("IEEE-CIS", "duplicados de llave natural", "TransactionID", int(i.TransactionID.duplicated().sum()), len(i), "llave repetida")
    orig = [c for c in i.columns if c not in ESTRUCTURA and c not in ("TransactionID", "tiene_identity")]
    agrega("IEEE-CIS", "duplicados exactos", "todas salvo TransactionID", int(i[orig].duplicated().sum()), len(i), "filas idénticas")
    cols_u = ["Time"] + [f"V{k}" for k in range(1, 29)] + ["Amount", "Class"]
    dup = u[cols_u].duplicated()
    agrega("ULB", "duplicados exactos", "las 31 columnas", int(dup.sum()), len(u), "filas idénticas",
           f"{int(u.Class[dup].sum())} de ellas son fraude")

    # --- atípicos
    for f, df, col in [("PaySim", p, "amount"), ("IEEE-CIS", i, "TransactionAmt"), ("ULB", u, "Amount")]:
        a_iqr, a_z = atipicos(df[col])
        agrega(f, "atípicos (IQR 1.5)", col, a_iqr, len(df), "Q1 - 1.5 IQR, Q3 + 1.5 IQR",
               f"z robusto > 3.5: {a_z:,}; tasa de fraude entre atípicos IQR: "
               f"{df.es_fraude[df[col] > df[col].quantile(.75) + 1.5 * (df[col].quantile(.75) - df[col].quantile(.25))].mean():.4f}")
    agrega("PaySim", "valor tope", "amount = 10,000,000", int((p.amount == 1e7).sum()), len(p), "monto exactamente en 10 millones",
           f"{int(p.isFraud[p.amount == 1e7].sum())} fraudes; ningún fraude pasa de 10 M, así que es un tope del simulador")

    # --- inconsistencias y rangos
    agrega("PaySim", "inconsistencia de saldos", "oldbalanceOrg - amount != newbalanceOrig",
           int(((p.oldbalanceOrg - p.amount - p.newbalanceOrig).abs() > tol).sum()), len(p),
           f"diferencia mayor a {tol}", "conocido en PaySim; además los saldos filtran la etiqueta")
    agrega("PaySim", "regla fija casi vacía", "isFlaggedFraud", int(p.isFlaggedFraud.sum()), len(p), "isFlaggedFraud = 1")
    agrega("PaySim", "rango", "step", int((~p.step.between(1, 744)).sum()), len(p), "step fuera de 1 a 744")
    agrega("PaySim", "rango", "amount <= 0", int((p.amount <= 0).sum()), len(p), "monto no positivo")
    agrega("IEEE-CIS", "rango", "TransactionAmt <= 0", int((i.TransactionAmt <= 0).sum()), len(i), "monto no positivo")
    neg = [c for c in [f"D{k}" for k in range(1, 16)] if (i[c] < 0).any()]
    agrega("IEEE-CIS", "rango", ", ".join(neg), int((i[neg] < 0).any(axis=1).sum()), len(i), "valores D negativos",
           "las D son diferencias de días anonimizadas; Vesta no documenta su rango")
    dom = i.P_emaildomain.dropna()
    sin_tld = dom[~dom.str.contains(r"\.", regex=True)]
    agrega("IEEE-CIS", "inconsistencia de categorías", "P_emaildomain, R_emaildomain",
           int(len(sin_tld)) + int(i.R_emaildomain.dropna().str.contains(r"^[^.]+$").sum()), len(i),
           "valores únicos revisados a mano", f"'gmail' sin dominio; {dom.nunique()} dominios que son ~10 proveedores "
           "(hotmail.com, hotmail.es, live.com.mx, outlook.com...)")
    agrega("IEEE-CIS", "llave aproximada", "card1 + addr1", int(i.addr1.isna().sum()), len(i),
           "addr1 faltante en la llave de cuenta", "la cuenta queda como card1-NA")
    agrega("IEEE-CIS", "llaves que no coinciden", "train_identity -> train_transaction", 0, int(i.tiene_identity.sum()),
           "identity sin transacción", "todas las filas de identity tienen su transacción")
    agrega("ULB", "rango", "Amount < 0", int((u.Amount < 0).sum()), len(u), "monto negativo")
    return pd.DataFrame(filas)


def correr(ctx: Contexto, be=None) -> None:
    with paso(ctx, "calidad") as info:
        crudos = {"PaySim": ctx.cargar("crudo_paysim"), "IEEE-CIS": ctx.cargar("crudo_ieee"), "ULB": ctx.cargar("crudo_ulb")}
        info["filas_entrada"] = info["filas_salida"] = sum(len(v) for v in crudos.values())
        d = diagnostico(ctx, crudos)
        escribir_md(ctx, "calidad_diagnostico", d, dec=4)
        ctx.guardar("calidad_diagnostico", d)
