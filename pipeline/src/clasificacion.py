"""Paso `clasificacion` (E3 · A2): ¿esta transacción de PaySim es fraude?

- Partición: la temporal de E2 (80 % más antiguo = entrenamiento, el resto = prueba).
- Validación: ventana creciente dentro de entrenamiento (TimeSeriesSplit), nunca toca prueba.
- Métrica principal: recall ponderado por monto con a lo más 0.5 % de legítimas marcadas
  (criterio de éxito de E0). PR-AUC desempata.
- Umbral: el más bajo que cumple FPR <= 0.5 % en validación (método en config: `umbral`).
- Prueba: se usa una sola vez, con el modelo y el umbral ya elegidos.
"""

from __future__ import annotations

import time
from itertools import product

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss, precision_recall_curve,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from . import graficas as g
from .comun import Contexto, escribir_json, escribir_md, log, paso
from .datos_modelo import CATEGORICAS, NOMBRES, NUMERICAS, tabla_paysim, variables_modelo

plt = g.plt

FAMILIA = {"trivial": "línea base trivial", "regla_actual": "línea base: regla actual",
           "regla_monto": "línea base: regla de monto", "logistica": "regresión logística",
           "arbol": "árbol CART", "boosting": "gradient boosting"}
TIPOS_RIESGO = ["TRANSFER", "CASH_OUT"]


# --------------------------------------------------------------------------- modelos
def construir(nombre: str, params: dict, semilla: int):
    if nombre == "trivial":
        return DummyClassifier(strategy="prior")
    cat = ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAS)
    if nombre == "logistica":
        num = Pipeline([("imp", SimpleImputer(strategy="median", add_indicator=True)), ("esc", StandardScaler())])
        modelo = LogisticRegression(C=params["C"], class_weight="balanced", max_iter=2000)
    elif nombre == "arbol":
        num = SimpleImputer(strategy="constant", fill_value=-1, add_indicator=True)
        modelo = DecisionTreeClassifier(class_weight="balanced", random_state=semilla, **params)
    elif nombre == "boosting":
        num = "passthrough"   # maneja los faltantes de forma nativa
        modelo = HistGradientBoostingClassifier(class_weight="balanced", max_iter=200, early_stopping=False,
                                                random_state=semilla, **params)
    else:
        raise ValueError(nombre)
    prep = ColumnTransformer([("num", num, NUMERICAS), cat])
    return Pipeline([("prep", prep), ("modelo", modelo)])


def score_regla(nombre: str, d: pd.DataFrame) -> np.ndarray:
    """Líneas base de negocio, sin nada que aprender."""
    if nombre == "regla_actual":       # la regla que ya trae PaySim: TRANSFER > 200,000
        return d["es_marcada_por_regla"].to_numpy(float)
    if nombre == "regla_monto":        # "lo más grande primero", solo en los tipos donde hay fraude
        return np.where(d["codigo_tipo"].isin(TIPOS_RIESGO), d["monto"], 0.0)
    raise ValueError(nombre)


def rejilla(espacio: dict) -> list[dict]:
    claves = list(espacio)
    return [dict(zip(claves, v)) for v in product(*(espacio[k] for k in claves))]


# --------------------------------------------------------------------------- métricas
def umbral_fpr(y: np.ndarray, s: np.ndarray, fpr_max: float) -> float:
    """Umbral más bajo con el que, marcando s >= umbral, a lo más fpr_max de las legítimas queda marcado."""
    leg = np.sort(s[y == 0])[::-1]
    k = int(np.floor(fpr_max * len(leg)))
    if k >= len(leg):
        return -np.inf
    return float(np.nextafter(leg[k], np.inf))


def metricas(y: np.ndarray, s: np.ndarray, monto: np.ndarray, umbral: float) -> dict:
    pred = s >= umbral
    tp, fp = int((pred & (y == 1)).sum()), int((pred & (y == 0)).sum())
    fn, tn = int((~pred & (y == 1)).sum()), int((~pred & (y == 0)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else np.nan
    dos_clases = 0 < y.sum() < len(y)
    return {
        "precision": prec, "recall": rec,
        "f1": 2 * prec * rec / (prec + rec) if prec + rec else 0.0,
        "recall_monto": monto[pred & (y == 1)].sum() / monto[y == 1].sum() if y.sum() else np.nan,
        "fpr": fp / (fp + tn) if fp + tn else np.nan,
        "roc_auc": roc_auc_score(y, s) if dos_clases else np.nan,
        "pr_auc": average_precision_score(y, s) if dos_clases else np.nan,
        "tasa_alerta": pred.mean(), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
    }


METRICAS_TABLA = ["recall_monto", "precision", "recall", "f1", "pr_auc", "roc_auc"]


def resumen_folds(filas: list[dict]) -> dict:
    df = pd.DataFrame(filas)
    out = {}
    for m in METRICAS_TABLA + ["fpr"]:
        out[f"{m}_media"] = df[m].mean()
        out[f"{m}_de"] = df[m].std(ddof=1)
    return out


# --------------------------------------------------------------------------- validación
def validar(nombre, params, d, X, y, monto, folds, fpr_max, semilla):
    """Métricas por fold (umbral = punto FPR <= fpr_max de cada fold) y scores fuera de muestra."""
    oof = np.full(len(y), np.nan)
    filas = []
    for tr, va in folds:
        if nombre.startswith("regla"):
            s = score_regla(nombre, d.iloc[va])
        else:
            m = construir(nombre, params, semilla).fit(X.iloc[tr], y[tr])
            s = m.predict_proba(X.iloc[va])[:, 1]
        oof[va] = s
        filas.append(metricas(y[va], s, monto[va], umbral_fpr(y[va], s, fpr_max)))
    return filas, oof


def correr(ctx: Contexto, be=None) -> None:
    ctx3 = ctx.para("modelado")
    cfg = ctx.cfg["modelado"]["clasificacion"]
    semilla, fpr_max = ctx.cfg["semilla"], cfg["fpr_max"]
    with paso(ctx, "clasificacion") as info:
        d = tabla_paysim(ctx)
        info["filas_entrada"] = len(d)
        X, y, monto = variables_modelo(d), d["es_fraude"].to_numpy(), d["monto"].to_numpy()
        en_tr = (d["particion"] == "entrenamiento").to_numpy()
        itr, ite = np.flatnonzero(en_tr), np.flatnonzero(~en_tr)
        # la partición de E2 es temporal: todo lo de entrenamiento es anterior o igual a lo de prueba
        assert d["hora_absoluta"].iloc[itr].max() <= d["hora_absoluta"].iloc[ite].min()
        dtr, Xtr, ytr, mtr = d.iloc[itr].reset_index(drop=True), X.iloc[itr].reset_index(drop=True), y[itr], monto[itr]
        folds = list(TimeSeriesSplit(n_splits=cfg["folds"]).split(Xtr))

        particion(ctx3, d, en_tr, folds)

        # 1) búsqueda acotada por familia, solo con validación
        busqueda, mejores = [], {}
        candidatos = [("trivial", {}), ("regla_actual", {}), ("regla_monto", {})]
        candidatos += [(n, p) for n, esp in cfg["modelos"].items() for p in rejilla(esp)]
        for nombre, params in candidatos:
            t0 = time.time()
            filas, oof = validar(nombre, params, dtr, Xtr, ytr, mtr, folds, fpr_max, semilla)
            r = {"familia": nombre, "params": params, **resumen_folds(filas), "segundos": time.time() - t0}
            busqueda.append(r)
            log.info("   %-12s %-40s recall_monto=%.3f pr_auc=%.3f", nombre, params,
                     r["recall_monto_media"], r["pr_auc_media"])
            clave = (r["recall_monto_media"], r["pr_auc_media"])
            if nombre not in mejores or clave > mejores[nombre]["clave"]:
                mejores[nombre] = {"clave": clave, "params": params, "folds": filas, "oof": oof, "res": r}

        tb = pd.DataFrame([{"familia": FAMILIA[b["familia"]], "hiperparametros": fmt_params(b["params"]),
                            "recall_monto": b["recall_monto_media"], "pr_auc": b["pr_auc_media"],
                            "segundos": b["segundos"]} for b in busqueda])
        escribir_md(ctx3, "clasif_busqueda", tb)

        # 2) tabla comparativa con media ± desviación estándar
        comp = []
        for nombre, b in mejores.items():
            fila = {"modelo": FAMILIA[nombre], "hiperparametros": fmt_params(b["params"])}
            for m in METRICAS_TABLA:
                fila[m] = f"{b['res'][m + '_media']:.3f} ± {b['res'][m + '_de']:.3f}"
            comp.append(fila)
        escribir_md(ctx3, "clasif_comparacion", pd.DataFrame(comp))

        # 3) modelo final = mejor familia aprendida (las reglas y la base trivial no se eligen)
        aprendidos = {k: v for k, v in mejores.items() if k in cfg["modelos"]}
        final = max(aprendidos, key=lambda k: aprendidos[k]["clave"])
        b = mejores[final]
        oof, val = b["oof"], np.concatenate([va for _, va in folds])
        efecto = efecto_umbral(ytr[val], oof[val], mtr[val], cfg["costo_fn"])
        escribir_md(ctx3, "clasif_umbral", efecto, dec=4)

        # 4) ¿el umbral aguanta en el bloque siguiente? Se revisa SOLO con validación (último fold)
        diag = diagnostico_umbral(final, b["params"], Xtr, ytr, mtr, folds, oof, fpr_max, cfg["revision_max"], semilla)
        escribir_md(ctx3, "clasif_diagnostico_umbral", diag)

        # 5) modelo y umbrales según el método elegido; evaluación ÚNICA en prueba
        Xte, yte, mte, dte = X.iloc[ite], y[ite], monto[ite], d.iloc[ite]
        metodos = {}
        for metodo in ("oof", "reciente"):
            modelo_m, u_a, u_m = desplegar(metodo, final, b["params"], Xtr, ytr, folds, oof, val, fpr_max,
                                           cfg["revision_max"], semilla)
            s_m = modelo_m.predict_proba(Xte)[:, 1]
            metodos[metodo] = (modelo_m, u_a, u_m, s_m)
        metodo = cfg["umbral"]
        modelo, u_alta, u_media, s_te = metodos[metodo]
        m_te = metricas(yte, s_te, mte, u_alta)
        niveles = tres_niveles(yte, s_te, mte, u_alta, u_media)
        # antes vs. después del ajuste del checkpoint (el método "oof" fue el de la versión preliminar)
        escribir_md(ctx3, "clasif_ajuste_umbral", pd.DataFrame([
            {"metodo": DESC_METODO[k], "elegido": k == metodo, "umbral_alta": v[1], "umbral_media": v[2],
             **tres_niveles(yte, v[3], mte, v[1], v[2]), "pr_auc": average_precision_score(yte, v[3])}
            for k, v in metodos.items()]))
        base_te = {n: metricas(yte, score_regla(n, dte), mte, umbral_fpr(ytr[val], score_regla(n, dtr.iloc[val]), fpr_max))
                   for n in ("regla_actual", "regla_monto")}
        prueba_tabla = pd.DataFrame([{"modelo": FAMILIA[final] + " (final)", **sel(m_te)}] +
                                    [{"modelo": FAMILIA[n], **sel(v)} for n, v in base_te.items()])
        escribir_md(ctx3, "clasif_prueba", prueba_tabla)

        imp = importancia(modelo, Xte, yte, semilla)
        escribir_md(ctx3, "clasif_importancia", imp)
        grupos = por_grupo(dte, yte, s_te, mte, u_alta)
        escribir_md(ctx3, "clasif_grupos", grupos)

        figuras(ctx3, d, en_tr, ytr[val], oof[val], mtr[val], efecto, fpr_max, yte, s_te, u_alta, imp,
                score_regla("regla_monto", dte))

        escribir_json(ctx3, "clasif_metricas", {
            "metodo_umbral": metodo, "diagnostico_umbral": diag.to_dict(orient="records"),
            "modelo_final": final, "nombre_modelo_final": FAMILIA[final], "hiperparametros": b["params"],
            "umbral_alta": u_alta, "umbral_media": u_media, "fpr_max": fpr_max,
            "validacion": {k: v for k, v in b["res"].items()},
            "prueba": m_te, "prueba_brier": brier_score_loss(yte, s_te) if yte.sum() else None,
            "prueba_tres_niveles": niveles, "lineas_base_prueba": base_te,
            "meta_recall_monto": cfg["meta_recall_monto"], "revision_max": cfg["revision_max"],
        })
        info["filas_salida"] = len(ite)


DESC_METODO = {
    "oof": "preliminar: umbral de todos los folds de validación, modelo reentrenado con todo entrenamiento",
    "reciente": "ajustado: umbral del bloque de validación más reciente, con el mismo modelo que se usa",
}


def desplegar(metodo, final, params, Xtr, ytr, folds, oof, val, fpr_max, revision_max, semilla):
    """Devuelve (modelo, umbral alto, umbral medio) según cómo se fija el umbral."""
    if metodo == "oof":
        modelo = construir(final, params, semilla).fit(Xtr, ytr)
        u_a = umbral_fpr(ytr[val], oof[val], fpr_max)
        return modelo, u_a, umbral_media(oof[val], u_a, revision_max)
    if metodo == "reciente":
        a, b = folds[-1]
        modelo = construir(final, params, semilla).fit(Xtr.iloc[a], ytr[a])
        s = oof[b]                     # son justo las predicciones de este modelo sobre el último bloque
        u_a = umbral_fpr(ytr[b], s, fpr_max)
        return modelo, u_a, umbral_media(s, u_a, revision_max)
    raise ValueError(metodo)


def diagnostico_umbral(final, params, Xtr, ytr, mtr, folds, oof, fpr_max, revision_max, semilla) -> pd.DataFrame:
    """Simula cada método con los folds 1 a k-1 y lo aplica al último fold, que hace de 'futuro'.

    No usa el periodo de prueba: es la evidencia con la que se decidió el ajuste del checkpoint.
    """
    (a_k, b_k), (a_k1, b_k1) = folds[-1], folds[-2]
    filas = []
    # preliminar: umbral de los folds anteriores; el modelo del último fold ya está entrenado con todo lo anterior
    val_prev = np.concatenate([v for _, v in folds[:-1]])
    u = umbral_fpr(ytr[val_prev], oof[val_prev], fpr_max)
    um = umbral_media(oof[val_prev], u, revision_max)
    filas.append({"metodo": DESC_METODO["oof"], **tres_niveles(ytr[b_k], oof[b_k], mtr[b_k], u, um)})
    # ajustado: modelo entrenado antes del penúltimo bloque, umbral en el penúltimo, aplicado al último
    m = construir(final, params, semilla).fit(Xtr.iloc[a_k1], ytr[a_k1])
    u = umbral_fpr(ytr[b_k1], oof[b_k1], fpr_max)
    um = umbral_media(oof[b_k1], u, revision_max)
    s = m.predict_proba(Xtr.iloc[b_k])[:, 1]
    filas.append({"metodo": DESC_METODO["reciente"], **tres_niveles(ytr[b_k], s, mtr[b_k], u, um)})
    return pd.DataFrame(filas)


def fmt_params(p: dict) -> str:
    return ", ".join(f"{k}={v}" for k, v in p.items()) or "—"


def sel(m: dict) -> dict:
    return {k: m[k] for k in ("recall_monto", "fpr", "precision", "recall", "f1", "pr_auc", "roc_auc", "tp", "fp", "fn")}


def umbral_media(s: np.ndarray, u_alta: float, revision_max: float) -> float:
    """Umbral inferior de 'revisión humana': entre él y u_alta cae a lo más revision_max del volumen."""
    alta = (s >= u_alta).mean()
    q = 1 - min(1.0, alta + revision_max)
    u = float(np.nextafter(np.quantile(s, q, method="higher"), np.inf))
    return min(u, u_alta)


def tres_niveles(y, s, monto, u_alta, u_media) -> dict:
    alta, media = s >= u_alta, (s >= u_media) & (s < u_alta)
    mf = monto[y == 1].sum()
    return {
        "recall_monto_alta": monto[alta & (y == 1)].sum() / mf if mf else None,
        "recall_monto_alta_o_media": monto[(alta | media) & (y == 1)].sum() / mf if mf else None,
        "fpr_alta": (alta & (y == 0)).sum() / (y == 0).sum(),
        "volumen_media": media.mean(), "volumen_alta": alta.mean(),
        "fraudes_alta": int((alta & (y == 1)).sum()), "fraudes_media": int((media & (y == 1)).sum()),
        "fraudes_total": int(y.sum()),
    }


def efecto_umbral(y, s, monto, costo_fn) -> pd.DataFrame:
    filas = []
    for f in (0.001, 0.0025, 0.005, 0.01, 0.02, 0.05):
        u = umbral_fpr(y, s, f)
        m = metricas(y, s, monto, u)
        filas.append({"fpr_objetivo": f, "umbral": u, "recall_monto": m["recall_monto"], "recall": m["recall"],
                      "precision": m["precision"], "legitimas_marcadas": m["fp"], "fraudes_detectados": m["tp"],
                      "monto_fraude_no_detectado_x_costo": costo_fn * monto[(s < u) & (y == 1)].sum()})
    return pd.DataFrame(filas)


def particion(ctx, d, en_tr, folds) -> None:
    filas = []
    for nombre, mask in (("entrenamiento", en_tr), ("prueba", ~en_tr)):
        s = d[mask]
        filas.append({"conjunto": nombre, "transacciones": len(s), "fraudes": int(s.es_fraude.sum()),
                      "tasa_fraude": s.es_fraude.mean(), "dia_inicio": int(s.dia_relativo.min()),
                      "dia_fin": int(s.dia_relativo.max()), "hora_abs_inicio": int(s.hora_absoluta.min()),
                      "hora_abs_fin": int(s.hora_absoluta.max())})
    tr = d[en_tr].reset_index(drop=True)
    for i, (a, b) in enumerate(folds, 1):
        v = tr.iloc[b]
        filas.append({"conjunto": f"validación fold {i} (entrena con {len(a):,} anteriores)", "transacciones": len(b),
                      "fraudes": int(v.es_fraude.sum()), "tasa_fraude": v.es_fraude.mean(),
                      "dia_inicio": int(v.dia_relativo.min()), "dia_fin": int(v.dia_relativo.max()),
                      "hora_abs_inicio": int(v.hora_absoluta.min()), "hora_abs_fin": int(v.hora_absoluta.max())})
    escribir_md(ctx, "clasif_particion", pd.DataFrame(filas), dec=4)
    cuentas_tr = set(d.loc[en_tr, "cuenta_perfil"])
    te = d[~en_tr]
    escribir_json(ctx, "clasif_particion_cifras", {
        "prueba_destino_visto_en_entrenamiento": float(te["cuenta_perfil"].isin(cuentas_tr).mean()),
        "fraudes_prueba_destino_visto": float(te.loc[te.es_fraude == 1, "cuenta_perfil"].isin(cuentas_tr).mean()),
    })


def importancia(modelo, X, y, semilla) -> pd.DataFrame:
    r = permutation_importance(modelo, X, y, scoring="average_precision", n_repeats=5,
                               random_state=semilla, n_jobs=1)
    return (pd.DataFrame({"variable": X.columns, "nombre": [NOMBRES[c] for c in X.columns],
                          "caida_pr_auc_media": r.importances_mean, "caida_pr_auc_de": r.importances_std})
            .sort_values("caida_pr_auc_media", ascending=False).reset_index(drop=True))


def por_grupo(d, y, s, monto, u) -> pd.DataFrame:
    grupos = {
        "tipo": d["codigo_tipo"].astype(str).to_numpy(),
        "historial del destino": np.where(d["sin_historial"] == 1, "sin historial", "con historial"),
        "semana": ("semana " + ((d["dia_relativo"] - 1) // 7 + 1).astype(str)).to_numpy(),
    }
    filas = []
    for nombre, v in grupos.items():
        for valor in sorted(set(v)):
            m = v == valor
            if y[m].sum() == 0:
                continue
            r = metricas(y[m], s[m], monto[m], u)
            filas.append({"grupo": nombre, "valor": valor, "transacciones": int(m.sum()), "fraudes": int(y[m].sum()),
                          "recall_monto": r["recall_monto"], "recall": r["recall"], "precision": r["precision"],
                          "fpr": r["fpr"]})
    return pd.DataFrame(filas)


# --------------------------------------------------------------------------- figuras
def figuras(ctx, d, en_tr, yv, sv, mv, efecto, fpr_max, yte, ste, u, imp, regla_te) -> None:
    # distribución de clases
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.3))
    for ax, (nombre, mask) in zip(axs, (("Entrenamiento (días 1-15)", en_tr), ("Prueba (días 15-31)", ~en_tr))):
        c = d.loc[mask, "es_fraude"].value_counts().reindex([0, 1], fill_value=0)
        ax.bar(["Legítima", "Fraude"], c.values, color=[g.COLOR_CLASE[0], g.COLOR_CLASE[1]])
        ax.set_yscale("log")
        ax.set_title(f"{nombre}: {c[1] / c.sum():.2%} fraude")
        for i, v in enumerate(c.values):
            ax.text(i, v, f"{v:,}", ha="center", va="bottom")
    axs[0].set_ylabel("Transacciones (escala log)")
    fig.suptitle("El fraude es menos de 1 de cada 250 transacciones en ambos periodos", fontweight="bold")
    g.guardar(fig, ctx, "fig_e3_02_clases")

    # efecto del umbral (validación)
    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    fprs = np.logspace(-4, np.log10(0.2), 60)
    rm, pr = [], []
    for f in fprs:
        m = metricas(yv, sv, mv, umbral_fpr(yv, sv, f))
        rm.append(m["recall_monto"])
        pr.append(m["precision"])
    ax.plot(fprs * 100, rm, color=g.COLOR_CLASE[1], label="% del monto defraudado detectado")
    ax.plot(fprs * 100, pr, color=g.COLOR_CLASE[0], ls="--", label="precisión (de lo marcado, cuánto es fraude)")
    ax.axvline(fpr_max * 100, color=g.GRIS, ls=":")
    ax.text(fpr_max * 100, 0.02, " tope de E0: 0.5 %", color=g.GRIS)
    ax.set_xscale("log")
    ax.set_xlabel("% de transacciones legítimas marcadas (escala log)")
    ax.set_ylim(0, 1.02)
    ax.set_title("Más alertas detectan más dinero, pero la precisión cae (validación)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)
    g.guardar(fig, ctx, "fig_e3_03_umbral")

    # matriz de confusión en prueba
    pred = ste >= u
    cm = np.array([[((yte == 0) & ~pred).sum(), ((yte == 0) & pred).sum()],
                   [((yte == 1) & ~pred).sum(), ((yte == 1) & pred).sum()]])
    fig, ax = plt.subplots(figsize=(4.4, 3.6))
    ax.imshow(np.log10(cm + 1), cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center",
                    color="white" if np.log10(cm[i, j] + 1) > 3 else "#191919", fontsize=11)
    ax.set_xticks([0, 1], ["Pasa", "Alerta (alta)"])
    ax.set_yticks([0, 1], ["Legítima", "Fraude"])
    ax.set_xlabel("Decisión del modelo")
    ax.set_ylabel("Realidad")
    ax.grid(False)
    ax.set_title("Matriz de confusión en prueba")
    g.guardar(fig, ctx, "fig_e3_04_confusion")

    # PR y ROC en prueba, contra la regla de monto
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.6))
    for s, etiqueta, color, ls in ((ste, "modelo final", g.COLOR_CLASE[1], "-"),
                                   (regla_te, "regla de monto", g.COLOR_CLASE[0], "--")):
        p, r, _ = precision_recall_curve(yte, s)
        axs[0].plot(r, p, color=color, ls=ls, label=f"{etiqueta} (AP={average_precision_score(yte, s):.3f})")
        fp_, tp_, _ = roc_curve(yte, s)
        axs[1].plot(fp_, tp_, color=color, ls=ls, label=f"{etiqueta} (AUC={roc_auc_score(yte, s):.3f})")
    axs[0].axhline(yte.mean(), color=g.GRIS, ls=":", label=f"azar ({yte.mean():.3%})")
    axs[0].set_xlabel("Recall")
    axs[0].set_ylabel("Precisión")
    axs[0].set_title("Curva precisión-recall (prueba)")
    axs[1].plot([0, 1], [0, 1], color=g.GRIS, ls=":")
    axs[1].set_xlabel("Tasa de falsos positivos")
    axs[1].set_ylabel("Recall")
    axs[1].set_title("Curva ROC (prueba)")
    for ax in axs:
        ax.legend(loc="lower right" if ax is axs[1] else "upper right", fontsize=8)
    g.guardar(fig, ctx, "fig_e3_05_pr_roc")

    # importancia por permutación
    fig, ax = plt.subplots(figsize=(6.8, 3.6))
    imp = imp.iloc[::-1]
    ax.barh(imp["nombre"], imp["caida_pr_auc_media"], xerr=imp["caida_pr_auc_de"], color=g.COLOR_CLASE[0])
    ax.set_xlabel("Cuánto cae el PR-AUC en prueba al revolver la variable")
    ax.set_title("Tipo, hora y monto pesan más; el historial del destino suma después")
    g.guardar(fig, ctx, "fig_e3_06_importancia")
