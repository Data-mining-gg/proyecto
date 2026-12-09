# Paso 5

from __future__ import annotations

import re

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from . import estadistica as est
from .comun import Contexto, escribir_json, escribir_md, paso
from .graficas import COLOR_FUENTE, GRIS, LINEA_FUENTE, guardar, plt

HISTORIA = ["n_previas", "z_monto", "supera_max_historico", "horas_desde_previa", "sin_historial"]

# rol fijo: (variable, rol, a dónde va)
ROLES = {
    "PaySim": {
        "step": ("tiempo", "dim_fecha (dia_relativo, hora_del_dia)"),
        "type": ("dimensión", "dim_tipo_transaccion"),
        "nameOrig": ("llave", "dim_cuenta (rol origen)"), "nameDest": ("llave", "dim_cuenta (rol destino)"),
        "isFraud": ("etiqueta", "hechos.es_fraude"),
        "isFlaggedFraud": ("línea base de P3", "hechos.es_marcada_por_regla"),
    },
    "IEEE-CIS": {
        "TransactionID": ("llave", "hechos.id_transaccion_origen"), "TransactionDT": ("tiempo", "dim_fecha"),
        "ProductCD": ("dimensión", "dim_tipo_transaccion"), "isFraud": ("etiqueta", "hechos.es_fraude"),
        "card1": ("llave", "dim_cuenta (card1 + addr1)"),
    },
    "ULB": {
        "Time": ("tiempo", "dim_fecha"), "Class": ("etiqueta", "hechos.es_fraude"),
    },
}
FUGA = {
    "PaySim": {"oldbalanceOrg": "saldo_origen_antes (solo control)", "newbalanceOrig": "saldo_origen_despues (solo control)",
               "oldbalanceDest": None, "newbalanceDest": None},
}
ALIAS_MONTO = {"PaySim": "amount", "IEEE-CIS": "TransactionAmt", "ULB": "Amount"}


def holm(p: pd.Series) -> pd.Series:
    """Ajuste de Holm-Bonferroni (controla el error de familia)."""
    p = p.astype(float)
    orden = p.dropna().sort_values()
    m = len(orden)
    ajust = (orden * np.arange(m, 0, -1)).cummax().clip(upper=1)
    return ajust.reindex(p.index)


def tipo_variable(s: pd.Series) -> str:
    if not pd.api.types.is_numeric_dtype(s) or pd.api.types.is_bool_dtype(s):
        return "binaria" if s.dropna().nunique() <= 2 else "categórica"
    return "binaria" if s.dropna().nunique() <= 2 else "numérica"


def discretizar(s: pd.Series, en_train: pd.Series, bins: int) -> pd.Series:
    """Cortes por cuantiles de entrenamiento; NaN va en su propia categoría."""
    cortes = np.unique(s[en_train].dropna().quantile(np.linspace(0, 1, bins + 1)).to_numpy())
    if len(cortes) < 3:
        return s.astype("string").fillna("NaN")
    cortes[0], cortes[-1] = -np.inf, np.inf
    return pd.cut(s, cortes, duplicates="drop").astype("string").fillna("NaN")


def asociacion(df: pd.DataFrame, variables: list[str], y: pd.Series, en_train: pd.Series, bins: int) -> pd.DataFrame:
    filas = []
    for v in variables:
        s = df[v]
        t = tipo_variable(s)
        x = discretizar(s, en_train, bins) if t == "numérica" else s.astype("string").fillna("NaN")
        tabla = pd.crosstab(x[en_train], y[en_train])
        chi2, p, cv, bajas = est.cramer_v(tabla)
        rho = np.nan
        if t != "categórica":
            rho = pd.to_numeric(s[en_train], errors="coerce").astype(float).corr(y[en_train].astype(float), method="spearman")
        filas.append({"variable": v, "tipo": t, "faltantes": float(s.isna().mean()), "categorias_o_bins": int(tabla.shape[0]),
                      "chi2": chi2, "p": p, "v_cramer": cv, "celdas_esperada_menor_5": bajas, "rho_objetivo": rho})
    r = pd.DataFrame(filas)
    r["p_holm"] = holm(r.p)
    return r


def redundancia(df: pd.DataFrame, numericas: list[str], en_train: pd.Series, v: pd.Series, umbral: float):
    """Agrupa numéricas con |rho de Spearman| >= umbral; en cada par se queda la de mayor V de Cramér."""
    if len(numericas) < 2:
        return {}, pd.DataFrame()
    c = df.loc[en_train, numericas].astype(float).corr(method="spearman", min_periods=500)
    orden = sorted(numericas, key=lambda k: -v.get(k, 0))
    elegidas, quitada_por = [], {}
    for k in orden:
        rival = next((e for e in elegidas if abs(c.loc[k, e]) >= umbral), None) if elegidas else None
        if rival is None:
            elegidas.append(k)
        else:
            quitada_por[k] = (rival, float(c.loc[k, rival]))
    return quitada_por, c


def ajustar_pca(df: pd.DataFrame, cols: list[str], en_train: pd.Series, objetivo: float, semilla: int):
    """Imputa con la mediana de entrenamiento, estandariza y ajusta PCA solo con entrenamiento."""
    X = df[cols].astype(float)
    X = X.loc[:, X[en_train].notna().any()]          # columnas sin ningún dato en entrenamiento no aportan
    cols = list(X.columns)
    if len(cols) < 2:  # con muestras chicas puede no quedar nada que combinar
        return 0, np.array([]), np.empty((len(df), 0)), pd.DataFrame(index=cols)
    mediana = X[en_train].median()
    X = X.fillna(mediana)
    esc = StandardScaler().fit(X[en_train])
    Z = esc.transform(X)
    pca_full = PCA(random_state=semilla).fit(Z[en_train.to_numpy()])
    acum = np.cumsum(pca_full.explained_variance_ratio_)
    k = int(np.searchsorted(acum, objetivo) + 1)
    comp = pca_full.transform(Z)[:, :k]
    cargas = pd.DataFrame(pca_full.components_[:k].T, index=cols, columns=[f"PC{j + 1}" for j in range(k)])
    return k, acum, comp, cargas


def decidir(fuente: str, a: pd.DataFrame, quitada_por: dict, cfg: dict, en_pca: set) -> pd.DataFrame:
    dec, just, tecnicas = [], [], []
    for _, r in a.iterrows():
        v = r.variable
        t = "χ² + V de Cramér" + (" + Spearman" if r.tipo == "numérica" else "")
        if v in FUGA.get(fuente, {}):
            dec.append("descartar (fuga)")
            just.append("Fuga: en el fraude el monto es igual al saldo de origen y la cuenta queda en 0 (Fig. 10); "
                        "el saldo refleja la respuesta. El autor de PaySim pide no usarla")
        elif not (r.p_holm < cfg["alfa"] and r.v_cramer >= cfg["v_cramer_min"]):
            dec.append("descartar")
            just.append(f"Asociación con el fraude por debajo del criterio (p Holm = {r.p_holm:.2g}, V = {r.v_cramer:.3f})")
        elif v in quitada_por:
            rival, rho = quitada_por[v]
            dec.append("descartar (redundante)")
            just.append(f"|rho| = {abs(rho):.2f} con {rival}, que tiene mayor V de Cramér")
        elif v in en_pca:
            dec.append("combinar (PCA)")
            t += " + PCA"
            just.append(f"V = {r.v_cramer:.3f}. Variable anónima de Vesta: entra a las componentes de la familia V")
        else:
            dec.append("conservar")
            just.append(f"p Holm = {r.p_holm:.2g}, V = {r.v_cramer:.3f}" +
                        ("" if r.tipo != "numérica" else "; no es redundante con ninguna conservada"))
        tecnicas.append(t)
    a = a.assign(tecnicas=tecnicas, decision=dec, justificacion=just)
    return a


def preparar_fuente(fuente: str, df: pd.DataFrame, integ: pd.DataFrame) -> pd.DataFrame:
    """Agrega al dataset de la fuente las variables derivadas del perfil histórico (calculadas en limpieza)."""
    extra = integ[integ.fuente == fuente][["id_transaccion_origen", "hora_del_dia", "log_monto"] + HISTORIA]
    extra = extra[["id_transaccion_origen"] + [c for c in extra.columns if c not in df.columns]]
    df = df.merge(extra, on="id_transaccion_origen", how="left", validate="one_to_one")
    for c in ("supera_max_historico", "sin_historial"):
        df[c] = df[c].astype("float")
    if fuente == "ULB":
        df = df.drop(columns=HISTORIA)  # ULB no tiene cuenta: no hay historial
    return df


def candidatas(fuente: str, df: pd.DataFrame) -> list[str]:
    fuera = {"fuente", "fuente_key", "id_transaccion_origen", "dia_relativo", "hora_absoluta", "semana_relativa",
             "codigo_tipo", "cuenta_origen", "cuenta_destino", "cuenta_perfil", "monto", "es_fraude",
             "es_marcada_por_regla", "saldo_origen_antes", "saldo_origen_despues", "particion", "log_monto"}
    return [c for c in df.columns if c not in fuera and c not in ROLES[fuente]]


def fig_scree(ctx, curvas: dict):
    fig, ax = plt.subplots(figsize=(7.5, 4))
    for f, (acum, k, objetivo) in curvas.items():
        x = np.arange(1, len(acum) + 1)
        ax.plot(x, acum * 100, color=COLOR_FUENTE[f], ls=LINEA_FUENTE[f], marker="o", ms=2.5,
                label=f"{f}: {k} de {len(acum)} componentes llegan a {objetivo:.0%}")
    ax.axhline(curvas[next(iter(curvas))][2] * 100, color=GRIS, lw=1, ls="-.")
    ax.set_xscale("log")
    ax.set_xlabel("número de componentes (escala log)"); ax.set_ylabel("varianza explicada acumulada (%)")
    ax.set_ylim(0, 102); ax.legend(loc="lower right", fontsize=8)
    ax.set_title("Fig. 13. PCA: varianza acumulada por fuente (ajustado con entrenamiento)")
    guardar(fig, ctx, "fig13_pca_scree")


def fig_cramer(ctx, tablas: dict):
    fig, ejes = plt.subplots(1, 3, figsize=(12, 4.6))
    for ax, (f, a) in zip(ejes, tablas.items()):
        t = a.sort_values("v_cramer", ascending=False).head(15).iloc[::-1]
        colores = [COLOR_FUENTE[f] if d.startswith("conservar") or d.startswith("combinar") else "#cccccc"
                   for d in t.decision]
        tramas = ["" if d.startswith("conservar") or d.startswith("combinar") else "///" for d in t.decision]
        barras = ax.barh(t.variable, t.v_cramer, color=colores, edgecolor="white")
        for b, h in zip(barras, tramas):
            b.set_hatch(h)
        ax.axvline(ctx.cfg["reduccion"]["v_cramer_min"], color="#191919", lw=1, ls="--")
        ax.set_title(f"{f}: 15 con mayor V"); ax.set_xlabel("V de Cramér con es_fraude"); ax.tick_params(axis="y", labelsize=7.5)
    fig.suptitle("Fig. 14. Asociación con el fraude (gris rayado = descartada; línea = V mínima)", fontweight="bold")
    guardar(fig, ctx, "fig14_cramer_v")


def fig_corr_c(ctx, corr: pd.DataFrame):
    cols = [c for c in corr.columns if re.fullmatch(r"C\d+", c)]
    if not cols:
        return
    c = corr.loc[cols, cols]
    fig, ax = plt.subplots(figsize=(6.5, 5.6))
    im = ax.imshow(c, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols)), cols, rotation=90); ax.set_yticks(range(len(cols)), cols); ax.grid(False)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{c.iloc[i, j]:.2f}", ha="center", va="center", fontsize=6,
                    color="white" if abs(c.iloc[i, j]) > 0.6 else "#191919")
    fig.colorbar(im, ax=ax, label="rho de Spearman (entrenamiento)")
    ax.set_title("Fig. 15. IEEE-CIS: correlación entre los contadores C")
    guardar(fig, ctx, "fig15_correlacion_c_ieee")


def correr(ctx: Contexto, be=None) -> None:
    cfg = ctx.cfg["reduccion"]
    semilla = ctx.cfg["semilla"]
    with paso(ctx, "reduccion") as info:
        integ = ctx.cargar("limpio_integrado")
        fuentes = {"PaySim": ctx.cargar("limpio_paysim"), "IEEE-CIS": ctx.cargar("limpio_ieee"), "ULB": ctx.cargar("limpio_ulb")}
        info["filas_entrada"] = sum(len(v) for v in fuentes.values())
        decisiones, curvas, resumen_pca, tablas = [], {}, {}, {}
        descartadas_limpieza = ctx.cargar("calidad_diagnostico")
        for f, df in fuentes.items():
            df = preparar_fuente(f, df, integ)
            en_train = df.particion == "entrenamiento"
            y = df.es_fraude
            cand = candidatas(f, df)
            a = asociacion(df, cand, y, en_train, cfg["bins_numericas"])
            pasa = a[(a.p_holm < cfg["alfa"]) & (a.v_cramer >= cfg["v_cramer_min"]) & ~a.variable.isin(FUGA.get(f, {}))]
            numericas = pasa[pasa.tipo == "numérica"].variable.tolist()
            quitada_por, corr = redundancia(df, numericas, en_train, a.set_index("variable").v_cramer, cfg["rho_redundancia"])
            if f == "IEEE-CIS":
                fig_corr_c(ctx, corr)

            # PCA: en IEEE-CIS sobre la familia V que sobrevivió; en PaySim y ULB sobre las numéricas,
            # para documentar si conviene reducir
            sobrevivientes = [v for v in numericas if v not in quitada_por]
            if f == "IEEE-CIS":
                cols_pca = [v for v in sobrevivientes if re.fullmatch(r"V\d+", v)]
            elif f == "ULB":
                cols_pca = [f"V{k}" for k in range(1, 29)] + ["Amount"]
            else:
                cols_pca = [v for v in sobrevivientes]
            k, acum, comp, cargas = ajustar_pca(df, cols_pca, en_train, cfg["varianza_pca"], semilla)
            if k:
                curvas[f] = (acum, k, cfg["varianza_pca"])
                resumen_pca[f] = {"variables": len(cols_pca), "componentes_90": k,
                                  "varianza_primera": float(acum[0]),
                                  "cargas_principales_PC1": cargas["PC1"].abs().sort_values(ascending=False).head(5).round(3).to_dict()}
            else:
                resumen_pca[f] = {"variables": len(cols_pca), "componentes_90": 0, "nota": "menos de 2 variables: no se aplica PCA"}
            en_pca = set(cols_pca) if f == "IEEE-CIS" else set()
            a = decidir(f, a, quitada_por, cfg, en_pca)
            if f == "PaySim":
                a.loc[a.tipo == "numérica", "tecnicas"] += " + PCA"
            if f == "ULB":
                a.loc[a.variable.isin(cols_pca), "tecnicas"] += " + PCA"
            tablas[f] = a

            # variables con rol fijo y las descartadas en limpieza también llevan su fila
            fijas = pd.DataFrame([{"variable": v, "tipo": "—", "tecnicas": "ninguna (rol fijo)", "decision": f"conservar ({rol})",
                                   "justificacion": f"Va al DW como {destino}"} for v, (rol, destino) in ROLES[f].items()])
            limp = descartadas_limpieza.query("fuente == @f and problema == 'faltantes > 90 %'")
            quit = [] if limp.empty else limp.variable.iloc[0].split(", ")
            quit_df = pd.DataFrame([{"variable": v, "tipo": "—", "tecnicas": "diagnóstico de faltantes",
                                     "decision": "descartar (en limpieza)", "justificacion": "Más de 90 % de faltantes"} for v in quit])
            a = pd.concat([fijas, a, quit_df], ignore_index=True)
            a.insert(0, "fuente", f)
            decisiones.append(a)

            # dataset reducido: llaves + conservadas + componentes
            conservar = a[a.decision == "conservar"].variable.tolist()
            red = df[["id_transaccion_origen", "particion"] + conservar].copy()
            if f == "IEEE-CIS":
                for j in range(k):
                    red[f"v_pc{j + 1}"] = comp[:, j]
            red.insert(0, "fuente_key", int(df.fuente_key.iloc[0]))
            ctx.guardar(f"reducido_{f.split('-')[0].lower()}", red)
            if k:
                escribir_md(ctx, f"pca_cargas_{f.split('-')[0].lower()}", cargas.iloc[:, :min(5, k)].reset_index()
                            .rename(columns={"index": "variable"}), dec=3)

        d = pd.concat(decisiones, ignore_index=True)
        cols = ["fuente", "variable", "tipo", "faltantes", "v_cramer", "p_holm", "rho_objetivo", "tecnicas", "decision", "justificacion"]
        d = d[cols]
        escribir_md(ctx, "reduccion_decision_variables", d, dec=3)
        resumen = d.assign(decision_corta=d.decision.str.split(" \\(").str[0]).groupby(
            ["fuente", "decision"]).size().rename("variables").reset_index()
        escribir_md(ctx, "reduccion_resumen", resumen)
        escribir_json(ctx, "reduccion_pca", resumen_pca)
        if curvas:
            fig_scree(ctx, curvas)
        fig_cramer(ctx, tablas)
        info["filas_salida"] = info["filas_entrada"]
        info["detalle"] = {f: int((t.decision.isin(["conservar", "combinar (PCA)"])).sum()) for f, t in tablas.items()}
