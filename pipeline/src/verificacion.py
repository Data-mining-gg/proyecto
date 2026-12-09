"""Paso 7. Verificación antes vs. después: ¿la preparación conservó el fenómeno de E0?"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import estadistica as est
from .comun import Contexto, escribir_md, paso
from .graficas import COLOR_CLASE, guardar, plt

FUENTES = ["PaySim", "IEEE-CIS", "ULB"]


def medidas(d: pd.DataFrame, f: str) -> dict:
    x = d[d.fuente == f]
    r = {"filas": len(x), "fraudes": int(x.es_fraude.sum()), "tasa_fraude": x.es_fraude.mean(),
         "monto_media": x.monto.mean(), "monto_mediana": x.monto.median(), "monto_desv": x.monto.std(),
         "monto_iqr": x.monto.quantile(.75) - x.monto.quantile(.25), "monto_asimetria": float(x.monto.skew()),
         "gini_monto": est.gini(x.monto), "H_norm_tipo": est.entropia(x.codigo_tipo)["H_norm"]}
    if f != "ULB":
        c = x[x.cuenta_perfil.notna() & ~x.cuenta_perfil.str.startswith("M", na=False)]
        r["fraudes_sin_historial"] = c[c.es_fraude == 1].sin_historial.astype(float).mean()
        r["n_previas_mediana"] = c.n_previas.median()
    return r


def correr(ctx: Contexto, be=None) -> None:
    with paso(ctx, "verificacion") as info:
        antes, despues = ctx.cargar("crudo_integrado"), ctx.cargar("limpio_integrado")
        info["filas_entrada"], info["filas_salida"] = len(antes), len(despues)
        filas = []
        for f in FUENTES:
            a, d = medidas(antes, f), medidas(despues, f)
            for k in a:
                cambio = (d[k] - a[k]) / a[k] if a[k] not in (0, None) and not pd.isna(a[k]) else np.nan
                filas.append({"fuente": f, "medida": k, "antes": a[k], "despues": d[k], "cambio_relativo": cambio})
        t = pd.DataFrame(filas)
        escribir_md(ctx, "verificacion_antes_despues", t, dec=4)

        # variables por fuente antes/después de reducir
        dec = pd.read_csv(ctx.resultados / "reduccion_decision_variables.csv")
        red = dec.assign(queda=dec.decision.str.startswith("conservar") | dec.decision.str.startswith("combinar"))
        resumen = red.groupby("fuente").agg(variables_antes=("variable", "size"), variables_despues=("queda", "sum")).reset_index()
        escribir_md(ctx, "verificacion_variables", resumen)

        fig, ejes = plt.subplots(1, 3, figsize=(12, 3.6))
        for ax, f in zip(ejes, FUENTES):
            for datos, nombre, estilo, color in [(antes, "antes", "-", COLOR_CLASE[0]), (despues, "después", "--", COLOR_CLASE[1])]:
                for clase, ancho in ((0, 1.0), (1, 2.2)):
                    x = np.sort(np.log10(datos.monto[(datos.fuente == f) & (datos.es_fraude == clase)].to_numpy() + 1))
                    ax.plot(x, np.arange(1, len(x) + 1) / len(x), ls=estilo, color=color, lw=ancho,
                            label=f"{nombre} · {'fraude' if clase else 'legítima'}")
            ax.set_title(f); ax.set_xlabel("log10(monto + 1)"); ax.set_ylabel("proporción acumulada")
        ejes[0].legend(fontsize=7.5, loc="upper left")
        fig.suptitle("Fig. 17. Monto antes y después de la preparación (línea gruesa = fraude)", fontweight="bold")
        guardar(fig, ctx, "fig17_antes_despues")
