# Paso 6. Muestreo
from __future__ import annotations

import zlib

import numpy as np
import pandas as pd
from scipy import stats

from . import estadistica as est
from .comun import Contexto, escribir_md, paso
from .graficas import COLOR_CLASE, guardar, plt


def elegida(clave: pd.Series, fraccion: int, sal: str = "") -> pd.Series:
    """Misma regla que el script de E1. Con `sal` se obtiene una submuestra independiente de la primera
    (sin sal, crc32 % 20 dentro de crc32 % 10 == 0 se quedaría con la mitad, no con 1 de 20)."""
    return clave.astype(str).map(lambda k: zlib.crc32((sal + k).encode()) % fraccion == 0)


def comparar(nombre, pob: pd.DataFrame, mue: pd.DataFrame, alfa: float) -> list[dict]:
    filas = []
    ks = stats.ks_2samp(np.log1p(mue.monto), np.log1p(pob.monto))
    filas.append({"fuente": nombre, "variable": "monto", "prueba": "Kolmogorov-Smirnov",
                  "poblacion": f"mediana {pob.monto.median():,.2f}", "muestra": f"mediana {mue.monto.median():,.2f}",
                  "estadistico": ks.statistic, "p": ks.pvalue})
    for var in ("tipo", "hora_del_dia"):
        tabla = pd.concat([pob[var].value_counts().rename("pob"), mue[var].value_counts().rename("mue")], axis=1).fillna(0)
        chi2, p, v, _ = est.cramer_v(tabla)
        moda = pob[var].value_counts(normalize=True)
        filas.append({"fuente": nombre, "variable": var, "prueba": "chi-cuadrada (V de Cramér)",
                      "poblacion": f"{moda.index[0]}: {moda.iloc[0]:.3f}",
                      "muestra": f"{moda.index[0]}: {mue[var].value_counts(normalize=True).get(moda.index[0], 0):.3f}",
                      "estadistico": v, "p": p})
    tabla = pd.DataFrame({"pob": pob.es_fraude.value_counts(), "mue": mue.es_fraude.value_counts()}).fillna(0)
    chi2, p, v, _ = est.cramer_v(tabla)
    filas.append({"fuente": nombre, "variable": "es_fraude", "prueba": "chi-cuadrada (V de Cramér)",
                  "poblacion": f"tasa {pob.es_fraude.mean():.5f}", "muestra": f"tasa {mue.es_fraude.mean():.5f}",
                  "estadistico": v, "p": p})
    for f in filas:
        f["n_poblacion"], f["n_muestra"] = len(pob), len(mue)
        f["lectura"] = ("diferencia despreciable" if f["estadistico"] < 0.01 else "revisar") + \
                       ("" if f["p"] >= alfa else " (significativa por el tamaño de n)")
    return filas


def leer_poblacion(ctx: Contexto) -> dict | None:
    c = ctx.cfg["poblacion"]
    base = ctx.ruta(c["dir"])
    rutas = {k: base / c[k] for k in ("paysim", "ieee_transaction")}
    if not all(r.exists() for r in rutas.values()):
        return None
    p = pd.read_csv(rutas["paysim"], usecols=["step", "type", "amount", "nameDest", "isFraud"])
    p = pd.DataFrame({"monto": p.amount, "tipo": p.type, "hora_del_dia": (p.step - 1) % 24, "es_fraude": p.isFraud,
                      "clave": p.nameDest})
    i = pd.read_csv(rutas["ieee_transaction"], usecols=["TransactionDT", "TransactionAmt", "ProductCD", "card1", "isFraud"])
    i = pd.DataFrame({"monto": i.TransactionAmt, "tipo": i.ProductCD, "hora_del_dia": (i.TransactionDT // 3600) % 24,
                      "es_fraude": i.isFraud, "clave": i.card1})
    return {"PaySim": p, "IEEE-CIS": i}


def fig_representatividad(ctx, pob: dict, mue: dict):
    fig, ejes = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, f in zip(ejes, ["PaySim", "IEEE-CIS"]):
        for datos, nombre, estilo, color in [(pob[f], "población", "-", COLOR_CLASE[0]), (mue[f], "muestra de staging", "--", COLOR_CLASE[1])]:
            x = np.sort(np.log10(datos.monto.to_numpy() + 1))
            ax.plot(x, np.arange(1, len(x) + 1) / len(x), ls=estilo, color=color, label=f"{nombre} (n = {len(x):,})")
        ax.set_title(f); ax.set_xlabel("log10(monto + 1)"); ax.set_ylabel("proporción acumulada")
        ax.legend(loc="upper left", fontsize=8)
    fig.suptitle("Fig. 16. Distribución acumulada del monto: población contra muestra de staging", fontweight="bold")
    guardar(fig, ctx, "fig16_representatividad")


def generar_muestra_repo(ctx: Contexto) -> None:
    """Arma data/sample/ a partir del staging completo (no se usa en el flujo normal)."""
    m = ctx.cfg["muestreo"]["muestra_repo"]
    origen = ctx.cfg["perfiles"]["completo"]
    destino = ctx.cfg["perfiles"]["muestra"]
    o = ctx.ruta(origen["staging_dir"])
    d = ctx.ruta(destino["staging_dir"])
    d.mkdir(parents=True, exist_ok=True)
    p = pd.read_csv(o / origen["paysim"])
    p[elegida(p.nameDest, m["fraccion_paysim"], sal="repo:")].to_csv(d / destino["paysim"], index=False)
    t = pd.read_csv(o / origen["ieee_transaction"], low_memory=False)
    t = t[elegida(t.card1, m["fraccion_ieee"], sal="repo:")]
    t.to_csv(d / destino["ieee_transaction"], index=False)
    i = pd.read_csv(o / origen["ieee_identity"])
    i[i.TransactionID.isin(t.TransactionID)].to_csv(d / destino["ieee_identity"], index=False)
    u = pd.read_csv(o / origen["ulb"])
    u.sample(frac=1 / m["fraccion_ulb"], random_state=ctx.cfg["semilla"]).to_csv(d / destino["ulb"], index=False)


def correr(ctx: Contexto, be=None) -> None:
    cfg = ctx.cfg["muestreo"]
    with paso(ctx, "muestreo") as info:
        integ = ctx.cargar("limpio_integrado")
        info["filas_entrada"] = info["filas_salida"] = len(integ)
        decision = pd.DataFrame([
            {"aspecto": "Población", "PaySim": "6,362,620 transacciones (744 pasos)", "IEEE-CIS": "590,540 transacciones de train",
             "ULB": "284,807 transacciones"},
            {"aspecto": "Método", "PaySim": "Conglomerados: 1 de cada 10 cuentas destino (crc32 de nameDest) con todas sus transacciones",
             "IEEE-CIS": "Conglomerados: 1 de cada 10 tarjetas (crc32 de card1) con todas sus transacciones; identity filtrada por TransactionID",
             "ULB": "Sin muestreo (cabe completa en BigQuery)"},
            {"aspecto": "Tamaño en staging", "PaySim": f"{(integ.fuente == 'PaySim').sum():,}",
             "IEEE-CIS": f"{(integ.fuente == 'IEEE-CIS').sum():,}", "ULB": f"{(integ.fuente == 'ULB').sum():,} (sin duplicados)"},
            {"aspecto": "Semilla", "PaySim": "No aplica: crc32 es determinista (misma cuenta, misma decisión)",
             "IEEE-CIS": "No aplica: crc32 es determinista", "ULB": "—"},
            {"aspecto": "Submuestreo o sobremuestreo por desbalance", "PaySim": "No en E2: se hará en el modelado, solo con entrenamiento",
             "IEEE-CIS": "No en E2", "ULB": "No en E2"},
        ])
        escribir_md(ctx, "muestreo_decision", decision)
        if ctx.perfil != "completo":  # la muestra del repo es una submuestra: no se compara con la población
            info["detalle"] = "perfil muestra: verificación de representatividad omitida"
            return
        pob = leer_poblacion(ctx)
        if pob is None:
            info["detalle"] = "sin CSV originales en data/raw: se conserva la verificación publicada"
            return
        crudo = ctx.cargar("crudo_integrado")
        mue = {f: crudo[crudo.fuente == f].rename(columns={"codigo_tipo": "tipo"}) for f in ("PaySim", "IEEE-CIS")}
        # la muestra debe ser exactamente las cuentas elegidas por crc32
        for f, col in (("PaySim", "clave"), ("IEEE-CIS", "clave")):
            esperadas = int(elegida(pob[f][col], cfg["fraccion_cuentas"]).sum())
            assert esperadas == len(mue[f]), f"{f}: la muestra no coincide con la regla crc32 ({esperadas} != {len(mue[f])})"
        filas = comparar("PaySim", pob["PaySim"], mue["PaySim"], cfg["ks_alfa"]) + \
            comparar("IEEE-CIS", pob["IEEE-CIS"], mue["IEEE-CIS"], cfg["ks_alfa"])
        escribir_md(ctx, "muestreo_representatividad", pd.DataFrame(filas), dec=4)
        fig_representatividad(ctx, pob, mue)
