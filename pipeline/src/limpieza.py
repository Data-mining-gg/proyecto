# Paso 4. Limpieza

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from .comun import Contexto, escribir_md, paso
from .ingesta import COLS_COMUNES, perfil_historico

PROVEEDOR = {  # dominios de correo -> proveedor (regla de mapeo para las inconsistencias)
    "gmail": "gmail", "googlemail": "gmail",
    "yahoo": "yahoo", "ymail": "yahoo", "rocketmail": "yahoo",
    "hotmail": "microsoft", "outlook": "microsoft", "live": "microsoft", "msn": "microsoft",
    "icloud": "apple", "me": "apple", "mac": "apple",
    "aol": "aol", "aim": "aol", "anonymous": "anonymous",
    "comcast": "comcast", "att": "att", "sbcglobal": "att", "bellsouth": "att", "prodigy": "att",
}


class Registro:
    def __init__(self):
        self.filas = []

    def __call__(self, fuente, problema, variable, afectadas, decision, justificacion):
        self.filas.append({"fuente": fuente, "problema": problema, "variable": variable,
                           "filas_o_celdas": int(afectadas), "decision": decision, "justificacion": justificacion})

    def df(self) -> pd.DataFrame:
        return pd.DataFrame(self.filas)


def particion(df: pd.DataFrame, frac: float) -> pd.Series:
    """El `frac` más antiguo de las transacciones de cada fuente = entrenamiento.

    Es un corte por cantidad de transacciones (cuantil de hora_absoluta), no por días."""
    corte = df.groupby("fuente_key").hora_absoluta.transform(lambda s: s.quantile(frac))
    return np.where(df.hora_absoluta <= corte, "entrenamiento", "prueba")


def proveedor(s: pd.Series) -> pd.Series:
    base = s.str.split(".").str[0]
    return base.map(PROVEEDOR).fillna(base).where(s.notna(), "FALTANTE")


def raras_a_otros(s: pd.Series, en_train: pd.Series, umbral: float) -> tuple[pd.Series, int]:
    s = s.astype("string").fillna("FALTANTE")
    frec = s[en_train].value_counts(normalize=True)
    validas = set(frec[frec >= umbral].index) | {"FALTANTE", "SIN_IDENTITY"}
    nuevo = s.where(s.isin(validas), "OTROS")
    return nuevo, int((nuevo != s).sum())


def limpiar_paysim(p: pd.DataFrame, reg: Registro) -> pd.DataFrame:
    p = p.copy()
    p["monto_en_tope"] = (p.amount == 1e7).astype("int64")
    reg("PaySim", "valor tope", "amount", p.monto_en_tope.sum(), "conservar y marcar con monto_en_tope",
        "Es un límite del simulador, no un error de captura. Quitar esas filas borraría 28 fraudes")
    atip = p.amount > p.amount.quantile(.75) + 1.5 * (p.amount.quantile(.75) - p.amount.quantile(.25))
    veces = p.isFraud[atip].mean() / p.isFraud.mean()
    reg("PaySim", "atípicos", "amount", atip.sum(), "conservar; para análisis se usa log(1 + monto)",
        f"La tasa de fraude entre atípicos es {veces:.1f} veces la general: son justo el fenómeno de P1 y P3")
    p["es_destino_comercio"] = p.nameDest.str.startswith("M").astype("int64")
    reg("PaySim", "ceros estructurales", "oldbalanceDest, newbalanceDest", p.es_destino_comercio.sum(),
        "conservar los ceros y marcar es_destino_comercio", "Los comercios no llevan saldo en PaySim: el 0 no es un dato perdido")
    reg("PaySim", "inconsistencia de saldos", "oldbalanceOrg, newbalanceOrig",
        ((p.oldbalanceOrg - p.amount - p.newbalanceOrig).abs() > 0.01).sum(),
        "no corregir; se guarda solo saldo origen en el DW como control y no entra al modelado",
        "No hay forma de saber cuál de los tres valores está mal, y el autor avisa que los saldos filtran la etiqueta")
    return p


def limpiar_ieee(i: pd.DataFrame, reg: Registro, cfg: dict) -> pd.DataFrame:
    i = i.copy()
    umbral_na, umbral_raro = cfg["max_faltantes_variable"], cfg["categoria_rara"]
    en_train = i.particion == "entrenamiento"
    protegidas = set(COLS_COMUNES) | {"tiene_identity", "particion", "TransactionID", "isFraud"}
    na = i.isna().mean()
    quitar = [c for c in na.index if na[c] > umbral_na and c not in protegidas]
    reg("IEEE-CIS", "faltantes > 90 %", ", ".join(quitar), len(quitar), f"descartar {len(quitar)} variables",
        "Con menos de 10 % de datos no se puede estimar nada estable; imputar inventaría más del 90 % de la columna")
    i = i.drop(columns=quitar)

    i["addr1_faltante"] = i.addr1.isna().astype("int64")
    reg("IEEE-CIS", "faltantes", "addr1, addr2", i.addr1_faltante.sum(),
        "conservar filas; marcar addr1_faltante; la cuenta queda como card1-NA",
        "La ausencia no es al azar: la tasa de fraude sin addr1 es 4 veces mayor. Borrar o imputar escondería esa señal")
    i["tiene_identity"] = i.tiene_identity.astype("int64")
    ident_cat = [c for c in i.columns if re.fullmatch(r"id_\d\d", c) and not pd.api.types.is_numeric_dtype(i[c])]
    ident_cat += [c for c in ("DeviceType", "DeviceInfo") if c in i.columns]
    for c in ident_cat:
        i[c] = i[c].astype("string").where(i.tiene_identity == 1, "SIN_IDENTITY")
    reg("IEEE-CIS", "faltantes estructurales", "id_* categóricas, DeviceType, DeviceInfo", (i.tiene_identity == 0).sum(),
        "categoría SIN_IDENTITY e indicador tiene_identity",
        "No es dato perdido: la transacción no tiene registro de identity. La tasa de fraude cambia mucho entre ambos grupos")

    antes = i.P_emaildomain.copy()
    for c in ("P_emaildomain", "R_emaildomain"):
        i[c] = proveedor(i[c].astype("string"))
    reg("IEEE-CIS", "inconsistencia de categorías", "P_emaildomain, R_emaildomain",
        (antes.notna() & (antes.astype("string") != i.P_emaildomain)).sum(),
        "mapear dominio a proveedor (gmail.com y gmail -> gmail; hotmail, outlook, live y msn -> microsoft; ...)",
        f"Son el mismo proveedor escrito distinto: {antes.nunique()} dominios quedan en "
        f"{i.P_emaildomain[i.P_emaildomain != 'FALTANTE'].nunique()} proveedores (antes de agrupar raras)")

    cat = ["ProductCD", "card4", "card6", "P_emaildomain", "R_emaildomain"] + [f"M{k}" for k in range(1, 10)] + ident_cat
    cat = [c for c in cat if c in i.columns]
    nulos = int(i[cat].isna().sum().sum())
    total_otros = 0
    for c in cat:
        i[c], n = raras_a_otros(i[c], en_train, umbral_raro)
        total_otros += n
    reg("IEEE-CIS", "faltantes en categóricas", ", ".join(cat[:8]) + ", ...", nulos, "categoría FALTANTE",
        "En categóricas el faltante puede ser informativo; como categoría propia no se inventa un valor")
    reg("IEEE-CIS", "categorías raras", f"{len(cat)} categóricas", total_otros,
        f"agrupar las de menos de {umbral_raro:.0%} (en entrenamiento) en OTROS",
        "Con menos de 1 % no hay frecuencias esperadas >= 5 para chi-cuadrada y la entropía se infla con K")
    num = [c for c in i.columns if pd.api.types.is_float_dtype(i[c]) and c not in protegidas]
    reg("IEEE-CIS", "faltantes en numéricas", f"{len(num)} numéricas (C, D, V, dist, card)", int(i[num].isna().sum().sum()),
        "no se imputan en el dataset limpio; dentro del PCA se imputa con la mediana de entrenamiento",
        "Imputar aquí con todo el dataset sería fuga. Los árboles del modelado aceptan faltantes")
    reg("IEEE-CIS", "rango", "D4, D11, D15", (i[["D4", "D11", "D15"]] < 0).any(axis=1).sum(), "conservar",
        "Son 3 filas y Vesta no documenta el rango de las D; no hay base para decir que son error")
    reg("IEEE-CIS", "atípicos", "TransactionAmt",
        (i.TransactionAmt > i.TransactionAmt.quantile(.75) + 1.5 * (i.TransactionAmt.quantile(.75) - i.TransactionAmt.quantile(.25))).sum(),
        "conservar; para análisis se usa log(1 + monto)", "Montos altos legítimos y fraudulentos; la tasa de fraude entre ellos es mayor")
    return i


def limpiar_ulb(u: pd.DataFrame, reg: Registro) -> pd.DataFrame:
    cols = ["Time"] + [f"V{k}" for k in range(1, 29)] + ["Amount", "Class"]
    dup = u.duplicated(cols)
    reg("ULB", "duplicados exactos", "las 31 columnas", dup.sum(),
        "eliminar los duplicados y quedarse con la primera aparición",
        "Mismo segundo, mismo monto y mismas 28 componentes: es la misma transacción repetida. "
        f"Romperían la unicidad del grano y contarían doble {int(u.Class[dup].sum())} fraudes")
    u = u[~dup].copy()
    u["monto_cero"] = (u.Amount == 0).astype("int64")
    reg("ULB", "ceros", "Amount", u.monto_cero.sum(), "conservar y marcar monto_cero",
        f"Un cargo de 0 es posible (verificación de tarjeta) y {int(u.Class[u.monto_cero == 1].sum())} de ellos "
        "son fraude: es señal, no error")
    reg("ULB", "atípicos", "Amount",
        (u.Amount > u.Amount.quantile(.75) + 1.5 * (u.Amount.quantile(.75) - u.Amount.quantile(.25))).sum(),
        "conservar; para análisis se usa log(1 + monto)", "No hay evidencia de error de captura")
    return u


def correr(ctx: Contexto, be=None) -> None:
    cfg = ctx.cfg["limpieza"]
    frac = ctx.cfg["particion"]["fraccion_entrenamiento"]
    with paso(ctx, "limpieza") as info:
        reg = Registro()
        crudos = {"paysim": ctx.cargar("crudo_paysim"), "ieee": ctx.cargar("crudo_ieee"), "ulb": ctx.cargar("crudo_ulb")}
        info["filas_entrada"] = sum(len(v) for v in crudos.values())
        for df in crudos.values():
            df["particion"] = particion(df, frac)
        limpios = {"paysim": limpiar_paysim(crudos["paysim"], reg),
                   "ieee": limpiar_ieee(crudos["ieee"], reg, cfg),
                   "ulb": limpiar_ulb(crudos["ulb"], reg)}
        integrado = pd.concat([v[COLS_COMUNES + ["particion"]] for v in limpios.values()], ignore_index=True)
        integrado = pd.concat([integrado, perfil_historico(integrado)], axis=1)
        integrado["log_monto"] = np.log1p(integrado.monto)
        assert integrado.groupby("fuente_key").id_transaccion_origen.apply(lambda s: s.is_unique).all(), "grano no único"
        reg("todas", "perfil histórico", "n_previas, z_monto, ...", len(integrado), "recalcular después de limpiar",
            "Al quitar duplicados cambia el historial de las cuentas; el perfil se calcula sobre los datos limpios")
        for k, v in limpios.items():
            ctx.guardar(f"limpio_{k}", v)
        ctx.guardar("limpio_integrado", integrado)
        info["filas_salida"] = len(integrado)
        escribir_md(ctx, "registro_limpieza", reg.df())
        part = integrado.groupby(["fuente", "particion"]).agg(filas=("monto", "size"), fraudes=("es_fraude", "sum"),
                                                              desde_dia=("dia_relativo", "min"), hasta_dia=("dia_relativo", "max"))
        escribir_md(ctx, "particion_temporal", part.reset_index())
