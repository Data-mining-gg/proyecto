"""Paso `reglas` (E3 · A1): reglas de asociación con FP-Growth sobre PaySim.

Transacción = una transacción TRANSFER o CASH_OUT de PaySim (el grano del DW). Ítem = un atributo discretizado de esa
transacción ("tipo=TRANSFER", "monto=Q5", "destino=sin historial", "fraude=sí"...).
Se minan solo con la partición de entrenamiento; la de prueba sirve para ver si las reglas se sostienen.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from mlxtend.frequent_patterns import association_rules, fpgrowth

from . import graficas as g
from .comun import Contexto, escribir_json, escribir_md, log, paso
from .datos_modelo import tabla_paysim

plt = g.plt

FRANJAS = [(0, 6, "madrugada (0-5 h)"), (6, 12, "mañana (6-11 h)"), (12, 18, "tarde (12-17 h)"), (18, 24, "noche (18-23 h)")]


def _atributo(item: str) -> str:
    return item.split("=", 1)[0]


def cortes_monto(monto: pd.Series, en_train: pd.Series) -> np.ndarray:
    """Quintiles de entrenamiento, los mismos 5 cortes que usó la reducción de E2."""
    c = np.unique(monto[en_train].quantile(np.linspace(0, 1, 6)).to_numpy())
    c[0], c[-1] = -np.inf, np.inf
    return c


def construir_items(d: pd.DataFrame, cortes: np.ndarray) -> pd.DataFrame:
    """Una columna por atributo con el ítem como texto (o NaN si el atributo no aplica)."""
    it = pd.DataFrame(index=d.index)
    it["tipo"] = "tipo=" + d["codigo_tipo"].astype(str)
    etiquetas = []
    for i in range(len(cortes) - 1):
        lo = "" if np.isinf(cortes[i]) else f"{cortes[i]:,.0f}"
        hi = "" if np.isinf(cortes[i + 1]) else f"{cortes[i + 1]:,.0f}"
        rango = f"< {hi}" if not lo else (f">= {lo}" if not hi else f"{lo}-{hi}")
        etiquetas.append(f"monto=Q{i + 1} ({rango})")
    it["monto"] = pd.cut(d["monto"], cortes, labels=etiquetas, right=False).astype(str)
    hora = d["hora_del_dia"]
    it["franja"] = None
    for a, b, nombre in FRANJAS:
        it.loc[(hora >= a) & (hora < b), "franja"] = f"franja={nombre}"
    it["historial"] = np.where(d["sin_historial"] == 1, "destino=sin historial", "destino=con historial")
    # las dos siguientes solo existen cuando el destino tiene historial (si no, no se agrega ítem)
    sup = d["supera_max_historico"]
    it["maximo"] = np.select([sup == 1, sup == 0], ["monto>máximo previo del destino", "monto<=máximo previo del destino"],
                             default=None)
    z = d["z_monto"]
    it["desviacion"] = np.select([z.abs() <= 1, z.abs() <= 3, z.abs() > 3],
                                 ["desviación |z|<=1", "desviación 1<|z|<=3", "desviación |z|>3"], default=None)
    it["fraude"] = np.where(d["es_fraude"] == 1, "fraude=sí", "fraude=no")
    return it


def one_hot(items: pd.DataFrame) -> pd.DataFrame:
    largo = items.stack().dropna()
    largo = largo[largo.astype(str) != "None"]
    filas = largo.index.get_level_values(0)
    m = pd.crosstab(filas, largo.values).astype(bool)
    return m.reindex(items.index, fill_value=False)


# Relaciones que salen de cómo se construyen los ítems, no de los datos: una regla que solo dice
# eso es trivial (p. ej. "desviación |z|>3 -> destino=con historial" o "monto>máximo previo -> |z|>3").
DEPENDIENTES = {("maximo", "historial"), ("desviacion", "historial"), ("maximo", "desviacion")}


def es_trivial(antecedente: frozenset, consecuente: str) -> bool:
    ca = _atributo_item(consecuente)
    return any((_atributo_item(a), ca) in DEPENDIENTES or (ca, _atributo_item(a)) in DEPENDIENTES
               for a in antecedente)


def _atributo_item(item: str) -> str:
    if item.startswith("monto>") or item.startswith("monto<="):
        return "maximo"
    if item.startswith("desviación"):
        return "desviacion"
    if item.startswith("destino="):
        return "historial"
    return _atributo(item)


def minar(onehot: pd.DataFrame, soporte: float, confianza: float, max_items: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    frecuentes = fpgrowth(onehot, min_support=soporte, use_colnames=True, max_len=max_items)
    if frecuentes.empty:
        return frecuentes, pd.DataFrame()
    reglas = association_rules(frecuentes, num_itemsets=len(onehot), metric="confidence", min_threshold=confianza)
    reglas = reglas[reglas["consequents"].apply(len) == 1].copy()   # consecuente de un solo ítem
    return frecuentes, reglas


def filtrar(reglas: pd.DataFrame, frecuentes: pd.DataFrame, lift_min: float, mejora_min: float) -> pd.DataFrame:
    """Quita reglas triviales, débiles (lift bajo) y redundantes (una versión más corta ya dice lo mismo)."""
    sop = dict(zip(frecuentes["itemsets"], frecuentes["support"]))
    sop[frozenset()] = 1.0
    filas = []
    for r in reglas.itertuples():
        a, c = frozenset(r.antecedents), next(iter(r.consequents))
        if es_trivial(a, c) or r.lift < lift_min:
            continue
        # confianza de todas las versiones con antecedente más corto (incluye el vacío = tasa base)
        mejor_sub = max(sop[s | {c}] / sop[s] for k in range(len(a)) for s in map(frozenset, combinations(a, k)))
        if r.confidence < (1 + mejora_min) * mejor_sub:
            continue
        filas.append({"antecedente": " y ".join(sorted(a)), "consecuente": c, "n_items": len(a),
                      "soporte": r.support, "confianza": r.confidence, "lift": r.lift,
                      "conf_mejor_subregla": mejor_sub})
    out = pd.DataFrame(filas)
    if out.empty:
        return out
    return out.sort_values(["lift", "soporte"], ascending=[False, False]).reset_index(drop=True)


def medir_en(onehot: pd.DataFrame, antecedente: str, consecuente: str) -> dict:
    a = onehot[antecedente.split(" y ")].all(axis=1)
    ac = a & onehot[consecuente] if consecuente in onehot else a & False
    base = onehot[consecuente].mean() if consecuente in onehot else 0.0
    conf = ac.sum() / a.sum() if a.sum() else np.nan
    return {"n_antecedente": int(a.sum()), "soporte": ac.mean(), "confianza": conf,
            "lift": conf / base if base else np.nan}


def correr(ctx: Contexto, be=None) -> None:
    ctx3 = ctx.para("modelado")
    cfg = ctx.cfg["modelado"]["reglas"]
    with paso(ctx, "reglas") as info:
        d = tabla_paysim(ctx)
        info["filas_entrada"] = len(d)
        d = d[d["codigo_tipo"].isin(cfg["tipos"])].reset_index(drop=True)
        en_train = d["particion"] == "entrenamiento"
        items = construir_items(d, cortes_monto(d["monto"], en_train))
        oh = one_hot(items)
        oh_tr, oh_te = oh[en_train.to_numpy()], oh[~en_train.to_numpy()]

        # sensibilidad
        sens, guardado = [], {}
        for s, c in cfg["combinaciones"]:
            fr, rg = minar(oh_tr, s, c, cfg["max_items"])
            filt = filtrar(rg, fr, cfg["lift_min"], cfg["mejora_min"]) if len(rg) else pd.DataFrame()
            n_fraude = int((filt["consecuente"] == "fraude=sí").sum()) if len(filt) else 0
            sens.append({"soporte_min": s, "confianza_min": c, "itemsets_frecuentes": len(fr),
                         "reglas": len(rg), "reglas_tras_filtro": len(filt), "reglas_hacia_fraude": n_fraude,
                         "elegida": [s, c] == list(cfg["elegida"])})
            guardado[(s, c)] = (fr, rg, filt)
            log.info("   soporte=%s confianza=%s -> %d reglas (%d tras filtro)", s, c, len(rg), len(filt))
        escribir_md(ctx3, "reglas_sensibilidad", pd.DataFrame(sens), dec=4)

        fr, rg, filt = guardado[tuple(cfg["elegida"])]
        top = filt.head(cfg["top"]).copy()
        escribir_md(ctx3, "reglas_top", top[["antecedente", "consecuente", "soporte", "confianza", "lift"]], dec=4)
        filt.to_csv(ctx3.resultados / "reglas_filtradas.csv", index=False)

        # las reglas hacia fraude, medidas también en el periodo de prueba
        hacia = filt[filt["consecuente"] == "fraude=sí"].head(cfg["top"])
        val = []
        for r in hacia.itertuples():
            m = medir_en(oh_te, r.antecedente, r.consecuente)
            val.append({"antecedente": r.antecedente, "confianza_entrenamiento": r.confianza,
                        "lift_entrenamiento": r.lift, "n_prueba": m["n_antecedente"],
                        "confianza_prueba": m["confianza"], "lift_prueba": m["lift"]})
        escribir_md(ctx3, "reglas_fraude_prueba", pd.DataFrame(val), dec=4)

        escribir_json(ctx3, "reglas_cifras", {
            "tipos": cfg["tipos"],
            "fraudes_otros_tipos": int(tabla_paysim(ctx).query("codigo_tipo not in @cfg['tipos']")["es_fraude"].sum()),
            "fraudes_entrenamiento": int(oh_tr["fraude=sí"].sum()),
            "transacciones_entrenamiento": int(en_train.sum()),
            "transacciones_prueba": int((~en_train).sum()),
            "items_distintos": int(oh_tr.any().sum()),
            "items_por_transaccion": float(oh_tr.sum(axis=1).mean()),
            "tasa_fraude_entrenamiento": float(oh_tr["fraude=sí"].mean()),
            "reglas_elegida": len(rg), "reglas_tras_filtro": len(filt),
            "reglas_hacia_fraude": int((filt["consecuente"] == "fraude=sí").sum()),
        })
        figura(ctx3, filt)
        info["filas_salida"] = len(filt)


def figura(ctx: Contexto, filt: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    es_f = filt["consecuente"] == "fraude=sí"
    sc = ax.scatter(filt.loc[~es_f, "soporte"], filt.loc[~es_f, "confianza"], c=np.log10(filt.loc[~es_f, "lift"]),
                    cmap="viridis", s=14, alpha=0.7, vmin=0, vmax=np.log10(filt["lift"].max()), label="otras reglas")
    ax.scatter(filt.loc[es_f, "soporte"], filt.loc[es_f, "confianza"], c=np.log10(filt.loc[es_f, "lift"]),
               cmap="viridis", s=60, marker="D", edgecolor="#f47230", linewidth=1.4,
               vmin=0, vmax=np.log10(filt["lift"].max()), label="consecuente = fraude")
    ax.set_xscale("log")
    ax.set_xlabel("Soporte (escala log)")
    ax.set_ylabel("Confianza")
    ax.set_title("Las reglas hacia fraude tienen soporte bajo pero lift de decenas a cientos")
    cb = fig.colorbar(sc, ax=ax)
    cb.set_label("log10(lift)")
    ax.legend(handles=[Line2D([], [], ls="", marker="o", color=g.GRIS, label="otras reglas"),
                       Line2D([], [], ls="", marker="D", markerfacecolor="white", markeredgecolor="#f47230",
                              markeredgewidth=1.4, ms=8, label="consecuente = fraude")], loc="lower right")
    g.guardar(fig, ctx, "fig_e3_01_reglas_dispersion")
