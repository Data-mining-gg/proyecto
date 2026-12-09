# Paso 2 EDA 

from __future__ import annotations

import numpy as np
import pandas as pd

from . import estadistica as est
from .comun import Contexto, escribir_json, escribir_md, paso
from .graficas import (COLOR_CLASE, COLOR_FUENTE, GRIS, LINEA_FUENTE, NOMBRE_CLASE, TRAMA_CLASE,
                       guardar, plt)

FUENTES = ["PaySim", "IEEE-CIS", "ULB"]


def franja(h: pd.Series) -> pd.Series:
    return pd.cut(h, [-1, 5, 11, 17, 23], labels=["madrugada", "manana", "tarde", "noche"]).astype(str)


# --------------------------------------------------------------------------- tablas
def resumen_dataset(d, crudos) -> pd.DataFrame:
    filas = []
    for f in FUENTES:
        x = d[d.fuente == f]
        filas.append({
            "fuente": f, "filas": len(x),
            "variables_originales": crudos[f].shape[1],
            "dias": int(x.dia_relativo.max() - x.dia_relativo.min() + 1),
            "semanas": int(x.semana_relativa.nunique()),
            "fraudes": int(x.es_fraude.sum()), "tasa_fraude": x.es_fraude.mean(),
            "cuentas_perfiladas": int(x.cuenta_perfil.nunique()) if x.cuenta_perfil.notna().any() else 0,
        })
    return pd.DataFrame(filas)


def tabla_descriptiva(d) -> pd.DataFrame:
    filas = []

    def agrega(var, etiqueta, grupo, serie):
        filas.append({"variable": var, "fuente": etiqueta, "grupo": grupo, **est.descriptiva(serie)})

    for f in FUENTES:
        x = d[d.fuente == f]
        agrega("monto", f, "todas", x.monto)
        for c in (0, 1):
            agrega("monto", f, NOMBRE_CLASE[c], x.monto[x.es_fraude == c])
    for f in ["PaySim", "IEEE-CIS"]:
        x = d[d.fuente == f]
        if f == "PaySim":  # comercios (M...) nunca repiten como destino; se perfilan las cuentas C
            x = x[x.cuenta_perfil.str.startswith("C", na=False)]
        agrega("n_previas", f, "todas", x.n_previas)
        agrega("horas_desde_previa", f, "todas", x.horas_desde_previa)
        porcuenta = x.groupby("cuenta_perfil").size()
        agrega("transacciones_por_cuenta", f, "cuentas", porcuenta)
    return pd.DataFrame(filas)


def comparacion_grupos(d) -> pd.DataFrame:
    """Numérica por grupo: mediana e IQR del monto por categoría y clase."""
    filas = []
    for f in ["PaySim", "IEEE-CIS"]:
        x = d[d.fuente == f]
        for (cat, c), g in x.groupby(["codigo_tipo", "es_fraude"]):
            q = g.monto.quantile([0.25, 0.5, 0.75])
            filas.append({"fuente": f, "categoria": cat, "clase": NOMBRE_CLASE[c], "n": len(g),
                          "mediana": q[0.5], "q1": q[0.25], "q3": q[0.75], "iqr": q[0.75] - q[0.25],
                          "media": g.monto.mean()})
    return pd.DataFrame(filas).sort_values(["fuente", "clase", "mediana"], ascending=[True, True, False])


def tabla_gini(d) -> tuple[pd.DataFrame, pd.DataFrame]:
    filas, semanal = [], []

    def agrega(var, unidad, fuente, grupo, x):
        filas.append({"variable": var, "unidad": unidad, "fuente": fuente, "grupo": grupo, "n_unidades": len(x),
                      "gini": est.gini(x), "top10_participacion": est.participacion_top(x),
                      "ceros": int((pd.Series(x) == 0).sum())})

    for f in FUENTES:
        x = d[d.fuente == f]
        agrega("monto", "transacción", f, "todas", x.monto)
        agrega("monto", "transacción", f, "Legítima", x.monto[x.es_fraude == 0])
        agrega("monto", "transacción", f, "Fraude", x.monto[x.es_fraude == 1])
    for f in ["PaySim", "IEEE-CIS"]:
        x = d[d.fuente == f]
        if f == "PaySim":
            x = x[x.cuenta_perfil.str.startswith("C", na=False)]
        agrega("transacciones", "cuenta perfilada", f, "todas", x.groupby("cuenta_perfil").size())
        agrega("monto total", "cuenta perfilada", f, "todas", x.groupby("cuenta_perfil").monto.sum())
        fr = x[x.es_fraude == 1].groupby("cuenta_perfil").monto.sum()
        agrega("monto defraudado", "cuenta con fraude", f, "Fraude", fr)
        for s, g in x.groupby("semana_relativa"):
            semanal.append({"fuente": f, "semana": s, "transacciones": len(g),
                            "gini_monto": est.gini(g.monto),
                            "gini_actividad": est.gini(g.groupby("cuenta_perfil").size())})
    return pd.DataFrame(filas), pd.DataFrame(semanal)


def tabla_entropia(d, crudos, umbral) -> tuple[pd.DataFrame, pd.DataFrame]:
    filas, grupos = [], []
    p, i = crudos["PaySim"], crudos["IEEE-CIS"]
    d = d.assign(franja=franja(d.hora_del_dia))
    variables = [
        ("tipo (type)", "PaySim", p["type"], None),
        ("tipo (ProductCD)", "IEEE-CIS", i["ProductCD"], None),
        ("franja horaria", "PaySim", d.loc[d.fuente == "PaySim", "franja"], None),
        ("franja horaria", "IEEE-CIS", d.loc[d.fuente == "IEEE-CIS", "franja"], None),
        ("franja horaria", "ULB", d.loc[d.fuente == "ULB", "franja"], None),
        ("red de tarjeta (card4)", "IEEE-CIS", i["card4"].fillna("FALTANTE"), None),
        ("tipo de tarjeta (card6)", "IEEE-CIS", i["card6"].fillna("FALTANTE"), None),
        ("dominio de correo (P_emaildomain), crudo", "IEEE-CIS", i["P_emaildomain"].fillna("FALTANTE"), None),
        ("dominio de correo (P_emaildomain), raras en OTROS", "IEEE-CIS",
         est.agrupar_raras(i["P_emaildomain"], umbral), None),
        ("dispositivo (DeviceType)", "IEEE-CIS", i["DeviceType"].fillna("SIN_IDENTITY"), None),
    ]
    for nombre, f, s, _ in variables:
        filas.append({"variable": nombre, "fuente": f, **est.entropia(s)})
    # por clase y por semana
    for nombre, f, col in [("tipo", "PaySim", "codigo_tipo"), ("tipo", "IEEE-CIS", "codigo_tipo"),
                           ("franja horaria", "PaySim", "franja"), ("franja horaria", "IEEE-CIS", "franja"),
                           ("franja horaria", "ULB", "franja")]:
        x = d[d.fuente == f]
        for c in (0, 1):
            e = est.entropia(x.loc[x.es_fraude == c, col])
            grupos.append({"variable": nombre, "fuente": f, "corte": "clase", "grupo": NOMBRE_CLASE[c], **e})
        if nombre == "tipo":
            for s, g in x.groupby("semana_relativa"):
                for c in (0, 1):
                    gg = g.loc[g.es_fraude == c, col]
                    if len(gg):
                        grupos.append({"variable": nombre, "fuente": f, "corte": f"semana {s}",
                                       "grupo": NOMBRE_CLASE[c], **est.entropia(gg)})
    return pd.DataFrame(filas), pd.DataFrame(grupos)


def tasa_por_categoria(d, crudos) -> pd.DataFrame:
    filas = []
    i = crudos["IEEE-CIS"].assign(addr1_faltante=crudos["IEEE-CIS"]["addr1"].isna().map({True: "falta", False: "presente"}),
                                  identity=crudos["IEEE-CIS"]["tiene_identity"].map({True: "con identity", False: "sin identity"}))
    d = d.assign(franja=franja(d.hora_del_dia))
    cortes = [("PaySim", "tipo", d[d.fuente == "PaySim"], "codigo_tipo"),
              ("IEEE-CIS", "tipo", d[d.fuente == "IEEE-CIS"], "codigo_tipo"),
              ("PaySim", "franja horaria", d[d.fuente == "PaySim"], "franja"),
              ("IEEE-CIS", "franja horaria", d[d.fuente == "IEEE-CIS"], "franja"),
              ("ULB", "franja horaria", d[d.fuente == "ULB"], "franja"),
              ("IEEE-CIS", "addr1", i, "addr1_faltante"),
              ("IEEE-CIS", "identity", i, "identity")]
    for f, var, x, col in cortes:
        g = x.groupby(col).es_fraude.agg(["size", "sum"]).reset_index()
        lo, hi = est.wilson(g["sum"], g["size"])
        for (_, r), a, b in zip(g.iterrows(), lo, hi):
            filas.append({"fuente": f, "variable": var, "categoria": r[col], "transacciones": int(r["size"]),
                          "fraudes": int(r["sum"]), "tasa_fraude": r["sum"] / r["size"], "ic95_inf": a, "ic95_sup": b})
    return pd.DataFrame(filas)


def semanal(d) -> pd.DataFrame:
    t = d.groupby(["fuente", "semana_relativa"]).agg(transacciones=("monto", "size"), fraudes=("es_fraude", "sum"),
                                                     dias=("dia_relativo", "nunique")).reset_index()
    t["tasa_fraude"] = t.fraudes / t.transacciones
    t["transacciones_por_dia"] = t.transacciones / t.dias
    t["fraudes_por_dia"] = t.fraudes / t.dias
    return t


def historial_p1(d) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Cuánto historial tiene la cuenta perfilada al momento de cada transacción."""
    x = d[d.fuente.isin(["PaySim", "IEEE-CIS"])].copy()
    x["subpoblacion"] = np.where(x.fuente == "IEEE-CIS", "tarjeta",
                                 np.where(x.cuenta_perfil.str.startswith("M", na=False), "destino comercio (M)", "destino cliente (C)"))
    x["historial"] = pd.cut(x.n_previas, [-1, 0, 1, 4, 10**6], labels=["0 previas", "1", "2 a 4", "5 o más"]).astype(str)
    t = (x.groupby(["fuente", "subpoblacion", "es_fraude", "historial"]).size().rename("n").reset_index())
    t["proporcion"] = t.n / t.groupby(["fuente", "subpoblacion", "es_fraude"]).n.transform("sum")
    t["clase"] = t.es_fraude.map(NOMBRE_CLASE)
    # tasa de fraude según si la cuenta destino ya tenía historial, por tipo (PaySim)
    p = x[x.fuente == "PaySim"]
    r = p.groupby(["codigo_tipo", "sin_historial"]).es_fraude.agg(["size", "sum"]).reset_index()
    lo, hi = est.wilson(r["sum"], r["size"])
    r = r.assign(tasa_fraude=r["sum"] / r["size"], ic95_inf=lo, ic95_sup=hi).rename(
        columns={"size": "transacciones", "sum": "fraudes"})
    return t[["fuente", "subpoblacion", "clase", "historial", "n", "proporcion"]], r


def fuga_saldos(p: pd.DataFrame, tol: float) -> pd.DataFrame:
    filas = []
    for c in (0, 1):
        x = p[p.isFraud == c]
        filas.append({
            "clase": NOMBRE_CLASE[c], "n": len(x),
            "monto_igual_saldo_origen": ((x.amount - x.oldbalanceOrg).abs() <= tol).mean(),
            "saldo_origen_queda_en_cero": (x.newbalanceOrig.abs() <= tol).mean(),
            "saldo_no_cuadra_origen": ((x.oldbalanceOrg - x.amount - x.newbalanceOrig).abs() > tol).mean(),
            "destino_con_saldos_en_cero": ((x.oldbalanceDest == 0) & (x.newbalanceDest == 0)).mean(),
            "monto_igual_10M": (x.amount == 1e7).sum(), "monto_mayor_10M": (x.amount > 1e7).sum(),
        })
    return pd.DataFrame(filas)


# --------------------------------------------------------------------------- figuras
def fig_monto(ctx, d):
    fig, ejes = plt.subplots(2, 3, figsize=(11, 5.6), sharex="col")
    for j, f in enumerate(FUENTES):
        x = d[d.fuente == f]
        lx = np.log10(x.monto + 1)
        for i, bins in enumerate([30, 120]):
            ax = ejes[i, j]
            for c in (0, 1):
                ax.hist(lx[x.es_fraude == c], bins=bins, density=True, histtype="step",
                        color=COLOR_CLASE[c], linestyle="-" if c == 0 else "--", lw=1.6,
                        label=NOMBRE_CLASE[c])
            ax.set_title(f"{f} · {bins} intervalos")
            ax.set_ylabel("densidad")
            if i == 1:
                ax.set_xlabel("log10(monto + 1) [moneda de la fuente]")
    ejes[0, 0].legend(loc="upper left")
    fig.suptitle("Fig. 1. Distribución del monto por fuente y clase (escala log10, dos anchos de intervalo)",
                  fontweight="bold")
    guardar(fig, ctx, "fig01_monto_histograma")


def fig_monto_grupos(ctx, d):
    fig, ejes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, f in zip(ejes, ["PaySim", "IEEE-CIS"]):
        x = d[d.fuente == f]
        orden = x.groupby("codigo_tipo").monto.median().sort_values(ascending=False).index
        datos, pos, etiquetas, colores = [], [], [], []
        for k, cat in enumerate(orden):
            for c in (0, 1):
                v = np.log10(x.monto[(x.codigo_tipo == cat) & (x.es_fraude == c)] + 1)
                if len(v):
                    datos.append(v); pos.append(k * 3 + c); colores.append(c)
            etiquetas.append(cat)
        bp = ax.boxplot(datos, positions=pos, widths=0.8, patch_artist=True, showfliers=False)
        for caja, c in zip(bp["boxes"], colores):
            caja.set(facecolor="white", edgecolor=COLOR_CLASE[c], hatch=TRAMA_CLASE[c], linewidth=1.4)
        for med in bp["medians"]:
            med.set(color="#191919", linewidth=1.6)
        ax.set_xticks([k * 3 + 0.5 for k in range(len(orden))], etiquetas)
        ax.set_title(f"{f}: monto por tipo (ordenado por mediana)")
        ax.set_ylabel("log10(monto + 1)")
        ax.set_xlabel("tipo de transacción")
    from matplotlib.patches import Patch
    ejes[0].legend(handles=[Patch(facecolor="white", edgecolor=COLOR_CLASE[c], hatch=TRAMA_CLASE[c],
                                  label=NOMBRE_CLASE[c]) for c in (0, 1)], loc="lower left")
    fig.suptitle("Fig. 2. Monto por tipo de transacción y clase (cajas sin atípicos; bigotes a 1.5 IQR)",
                 fontweight="bold")
    guardar(fig, ctx, "fig02_monto_por_tipo")


def fig_categorias(ctx, d, crudos, umbral):
    fig, ejes = plt.subplots(1, 3, figsize=(12, 3.8))
    for ax, (f, s, titulo) in zip(ejes, [
            ("PaySim", d.loc[d.fuente == "PaySim", "codigo_tipo"], "PaySim: type"),
            ("IEEE-CIS", d.loc[d.fuente == "IEEE-CIS", "codigo_tipo"], "IEEE-CIS: ProductCD")]):
        v = s.value_counts()
        ax.bar(v.index, v.values / 1000, color=COLOR_FUENTE[f], edgecolor="white", linewidth=2)
        ax.set_title(titulo); ax.set_ylabel("miles de transacciones"); ax.set_xlabel("categoría")
        ax.tick_params(axis="x", rotation=30)
    ax = ejes[2]
    v = est.agrupar_raras(crudos["IEEE-CIS"]["P_emaildomain"], umbral).value_counts()
    v = pd.concat([v.drop(["OTROS"], errors="ignore"), v.reindex(["OTROS"]).dropna()])
    ax.bar(range(len(v)), v.values / 1000, color=COLOR_FUENTE["IEEE-CIS"], edgecolor="white", linewidth=2)
    ax.set_xticks(range(len(v)), v.index, rotation=60, ha="right", fontsize=7.5)
    ax2 = ax.twinx(); ax2.grid(False)
    ax2.plot(range(len(v)), v.cumsum() / v.sum() * 100, color="#191919", marker="o", ms=3, lw=1.2)
    ax2.set_ylim(0, 105); ax2.set_ylabel("% acumulado (Pareto)")
    ax.set_title("IEEE-CIS: P_emaildomain (<1 % en OTROS)"); ax.set_ylabel("miles de transacciones")
    fig.suptitle("Fig. 3. Frecuencia de las categorías, ordenadas de mayor a menor", fontweight="bold")
    guardar(fig, ctx, "fig03_categorias")


def fig_tasas(ctx, tasas):
    sel = [("PaySim", "tipo"), ("IEEE-CIS", "tipo"), ("IEEE-CIS", "addr1"), ("IEEE-CIS", "identity")]
    fig, ejes = plt.subplots(1, 4, figsize=(12, 3.6), gridspec_kw={"width_ratios": [5, 5, 2, 2]})
    for ax, (f, var) in zip(ejes, sel):
        t = tasas[(tasas.fuente == f) & (tasas.variable == var)].sort_values("tasa_fraude", ascending=False)
        y = t.tasa_fraude * 100
        err = [(y - t.ic95_inf * 100).clip(lower=0), (t.ic95_sup * 100 - y).clip(lower=0)]
        ax.bar(t.categoria.astype(str), y, color=COLOR_FUENTE[f], edgecolor="white", linewidth=2,
               yerr=err, capsize=3, error_kw={"ecolor": "#191919", "lw": 1})
        ax.set_title(f"{f}: {var}"); ax.set_ylabel("tasa de fraude (%)")
        ax.tick_params(axis="x", rotation=30)
    fig.suptitle("Fig. 4. Tasa de fraude por categoría, con intervalo de confianza de 95 % (Wilson)",
                 fontweight="bold")
    guardar(fig, ctx, "fig04_tasa_fraude_categoria")


def fig_lorenz(ctx, d, g):
    fig, ejes = plt.subplots(1, 2, figsize=(10, 4.4))
    for f in FUENTES:
        x, y = est.lorenz(d.monto[d.fuente == f])
        gv = g.query("variable=='monto' and fuente==@f and grupo=='todas'").gini.iloc[0]
        ejes[0].plot(x, y, color=COLOR_FUENTE[f], ls=LINEA_FUENTE[f], label=f"{f} (G = {gv:.2f})")
    for f in ["PaySim", "IEEE-CIS"]:
        x = d[d.fuente == f]
        if f == "PaySim":
            x = x[x.cuenta_perfil.str.startswith("C", na=False)]
        cx, cy = est.lorenz(x.groupby("cuenta_perfil").size())
        gv = g.query("variable=='transacciones' and fuente==@f").gini.iloc[0]
        ejes[1].plot(cx, cy, color=COLOR_FUENTE[f], ls=LINEA_FUENTE[f], label=f"{f} (G = {gv:.2f})")
    for ax, t in zip(ejes, ["Monto por transacción", "Transacciones por cuenta perfilada"]):
        ax.plot([0, 1], [0, 1], color=GRIS, lw=1, ls="-.", label="igualdad perfecta")
        ax.set_title(t); ax.set_xlabel("proporción acumulada de unidades (de menor a mayor)")
        ax.set_ylabel("proporción acumulada del total"); ax.legend(loc="upper left"); ax.set_aspect("equal")
    fig.suptitle("Fig. 5. Curvas de Lorenz", fontweight="bold")
    guardar(fig, ctx, "fig05_lorenz")


def fig_semanas(ctx, gs, eg):
    fig, ejes = plt.subplots(1, 3, figsize=(12, 3.6))
    for f in ["PaySim", "IEEE-CIS"]:
        x = gs[gs.fuente == f]
        ejes[0].plot(x.semana, x.gini_monto, color=COLOR_FUENTE[f], ls=LINEA_FUENTE[f], marker="o", ms=4, label=f)
        ejes[1].plot(x.semana, x.gini_actividad, color=COLOR_FUENTE[f], ls=LINEA_FUENTE[f], marker="o", ms=4, label=f)
        e = eg[(eg.fuente == f) & eg.corte.str.startswith("semana") & (eg.grupo == "Legítima")]
        e = e.assign(semana=e.corte.str.split().str[1].astype(int)).sort_values("semana")
        ejes[2].plot(e.semana, e.H_norm, color=COLOR_FUENTE[f], ls=LINEA_FUENTE[f], marker="o", ms=4,
                     label=f"{f} legítimas")
        e = eg[(eg.fuente == f) & eg.corte.str.startswith("semana") & (eg.grupo == "Fraude")]
        e = e.assign(semana=e.corte.str.split().str[1].astype(int)).sort_values("semana")
        ejes[2].plot(e.semana, e.H_norm, color=COLOR_FUENTE[f], ls=LINEA_FUENTE[f], marker="s", ms=4,
                     alpha=0.55, label=f"{f} fraudes")
    titulos = ["Gini del monto", "Gini de transacciones por cuenta", "Entropía normalizada del tipo"]
    for ax, t in zip(ejes, titulos):
        ax.set_title(t); ax.set_xlabel("semana relativa"); ax.set_ylim(0, 1.05)
    ejes[0].set_ylabel("coeficiente (0 a 1)"); ejes[0].legend(); ejes[2].legend(fontsize=7)
    fig.suptitle("Fig. 6. Concentración y heterogeneidad por semana", fontweight="bold")
    guardar(fig, ctx, "fig06_gini_entropia_semana")


def fig_tiempo(ctx, d):
    fig, ejes = plt.subplots(2, 1, figsize=(11, 5.4))
    p = d[d.fuente == "PaySim"].groupby("hora_absoluta").agg(n=("monto", "size"), f=("es_fraude", "sum"))
    p = p.reindex(range(0, 744), fill_value=0)
    ejes[0].plot(p.index / 24 + 1, p.n, color=COLOR_CLASE[0], lw=1, label="todas")
    ejes[0].plot(p.index / 24 + 1, p.f, color=COLOR_CLASE[1], lw=1.2, ls="--", label="fraudes")
    ejes[0].set_yscale("symlog", linthresh=10)
    ejes[0].set_title("PaySim: transacciones por hora (eje y simétrico-logarítmico)")
    ejes[0].set_xlabel("día relativo"); ejes[0].set_ylabel("transacciones por hora"); ejes[0].legend()
    i = d[d.fuente == "IEEE-CIS"].groupby("dia_relativo").agg(n=("monto", "size"), f=("es_fraude", "mean"))
    ejes[1].plot(i.index, i.n, color=COLOR_CLASE[0], lw=1)
    ejes[1].set_ylabel("transacciones por día")
    ejes[1].set_title("IEEE-CIS: transacciones por día")
    ejes[1].set_xlabel("día relativo")
    fig.suptitle("Fig. 7. Volumen en el tiempo", fontweight="bold")
    guardar(fig, ctx, "fig07_serie_temporal")


def fig_hora(ctx, d):
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for f in FUENTES:
        x = d[d.fuente == f].groupby("hora_del_dia").es_fraude.agg(["mean", "size", "sum"])
        ax.plot(x.index, x["mean"] * 100, color=COLOR_FUENTE[f], ls=LINEA_FUENTE[f], marker="o", ms=3, label=f)
    ax.set_yscale("log")
    ax.set_xlabel("hora del día relativa (0 a 23)"); ax.set_ylabel("tasa de fraude (%, escala log)")
    ax.set_xticks(range(0, 24, 2)); ax.legend()
    ax.set_title("Fig. 8. Tasa de fraude por hora del día")
    guardar(fig, ctx, "fig08_fraude_por_hora")


def fig_historial(ctx, hist):
    orden = ["0 previas", "1", "2 a 4", "5 o más"]
    tonos = ["#f47230", "#f9b48f", "#9bb7d9", "#1f4e8c"]
    tramas = ["///", "", "..", ""]
    grupos = [("PaySim", "destino cliente (C)"), ("IEEE-CIS", "tarjeta")]
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    etiquetas, y = [], 0
    for f, sp in grupos:
        for c in ("Legítima", "Fraude"):
            t = hist[(hist.fuente == f) & (hist.subpoblacion == sp) & (hist.clase == c)].set_index("historial")
            izq = 0
            for k, h in enumerate(orden):
                v = t.proporcion.get(h, 0) * 100
                ax.barh(y, v, left=izq, color=tonos[k], hatch=tramas[k], edgecolor="white", linewidth=1.5,
                        label=h if y == 0 else None)
                if v >= 6:
                    ax.text(izq + v / 2, y, f"{v:.0f}%", ha="center", va="center", fontsize=8,
                            color="white" if k == 3 else "#191919")
                izq += v
            etiquetas.append(f"{f} · {c}")
            y += 1
    ax.set_yticks(range(len(etiquetas)), etiquetas); ax.invert_yaxis(); ax.grid(False)
    ax.set_xlabel("% de transacciones (PaySim: cuentas destino de cliente; IEEE-CIS: tarjeta card1+addr1)")
    ax.set_xlim(0, 100)
    fig.legend(title="transacciones previas de la cuenta", ncol=4, loc="outside lower center")
    fig.suptitle("Fig. 9. Historial previo de la cuenta perfilada al momento de la transacción", fontweight="bold")
    guardar(fig, ctx, "fig09_historial_cuenta")


def fig_fuga(ctx, p):
    fig, ax = plt.subplots(figsize=(6.2, 5))
    leg = p[p.isFraud == 0]
    hb = ax.hexbin(np.log10(leg.oldbalanceOrg + 1), np.log10(leg.amount + 1), gridsize=60, bins="log",
                   cmap="Blues", mincnt=1)
    fr = p[p.isFraud == 1]
    ax.scatter(np.log10(fr.oldbalanceOrg + 1), np.log10(fr.amount + 1), s=9, facecolor="none",
               edgecolor=COLOR_CLASE[1], lw=0.9, label="fraude")
    ax.plot([0, 8], [0, 8], color="#191919", lw=1, ls="--", label="monto = saldo de origen")
    fig.colorbar(hb, ax=ax, label="transacciones legítimas (escala log)")
    ax.set_xlabel("log10(saldo de origen antes + 1)"); ax.set_ylabel("log10(monto + 1)")
    ax.legend(loc="upper left"); ax.set_title("Fig. 10. PaySim: monto contra saldo de origen")
    guardar(fig, ctx, "fig10_fuga_saldos")


def fig_corr(ctx, p):
    cols = ["amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest", "step",
            "n_previas", "horas_desde_previa", "z_monto", "isFraud"]
    c = p[cols].corr(method="spearman")
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(c, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols)), cols, rotation=60, ha="right"); ax.set_yticks(range(len(cols)), cols)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{c.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if abs(c.iloc[i, j]) > 0.6 else "#191919")
    ax.grid(False)
    fig.colorbar(im, ax=ax, label="rho de Spearman")
    ax.set_title("Fig. 11. PaySim: correlación de Spearman entre numéricas")
    guardar(fig, ctx, "fig11_correlacion_paysim")
    return c


def fig_faltantes(ctx, i):
    fam = {}
    for col in i.columns:
        for pref in ["id_", "V", "C", "D", "M", "dist", "addr", "card", "P_email", "R_email", "Device"]:
            if col.startswith(pref) and (pref != "D" or col[1:].isdigit()) and (pref != "C" or col[1:].isdigit()) \
                    and (pref != "V" or col[1:].isdigit()) and (pref != "M" or col[1:].isdigit()):
                fam.setdefault(pref.rstrip("_"), []).append(col)
                break
    filas = [{"familia": k, "variables": len(v), "faltantes_medio": i[v].isna().mean().mean(),
              "faltantes_min": i[v].isna().mean().min(), "faltantes_max": i[v].isna().mean().max()}
             for k, v in fam.items()]
    t = pd.DataFrame(filas).sort_values("faltantes_medio", ascending=False)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.bar(t.familia, t.faltantes_medio * 100, color=COLOR_FUENTE["IEEE-CIS"], edgecolor="white", linewidth=2)
    ax.errorbar(t.familia, t.faltantes_medio * 100,
                yerr=[(t.faltantes_medio - t.faltantes_min) * 100, (t.faltantes_max - t.faltantes_medio) * 100],
                fmt="none", ecolor="#191919", capsize=3, lw=1)
    ax.set_ylabel("% de celdas faltantes"); ax.set_xlabel("familia de variables (barra = promedio, línea = mín. a máx.)")
    ax.set_title("Fig. 12. IEEE-CIS: faltantes por familia de variables")
    guardar(fig, ctx, "fig12_faltantes_ieee")
    return t


# --------------------------------------------------------------------------- paso
def correr(ctx: Contexto, be=None) -> None:
    umbral = ctx.cfg["limpieza"]["categoria_rara"]
    with paso(ctx, "eda") as info:
        d = ctx.cargar("crudo_integrado")
        crudos = {"PaySim": ctx.cargar("crudo_paysim"), "IEEE-CIS": ctx.cargar("crudo_ieee"),
                  "ULB": ctx.cargar("crudo_ulb")}
        info["filas_entrada"] = info["filas_salida"] = len(d)
        p = crudos["PaySim"].merge(d[d.fuente == "PaySim"][["id_transaccion_origen", "n_previas",
                                                             "horas_desde_previa", "z_monto"]],
                                   on="id_transaccion_origen")

        escribir_md(ctx, "eda_resumen", resumen_dataset(d, crudos))
        escribir_md(ctx, "eda_semanal", semanal(d), dec=4)
        desc = tabla_descriptiva(d)
        escribir_md(ctx, "eda_descriptiva", desc)
        base = ["variable", "fuente", "grupo", "n"]
        escribir_md(ctx, "eda_localizacion", desc[base + ["media", "mediana", "moda", "media_recortada_10", "p05", "q1", "q3",
                                                           "p95", "p99", "media/mediana"]])
        escribir_md(ctx, "eda_variabilidad", desc[base + ["rango", "desv_est", "iqr", "mad", "cv", "asimetria", "curtosis",
                                                           "desv/iqr"]])
        escribir_md(ctx, "eda_grupos", comparacion_grupos(d))
        g, gs = tabla_gini(d)
        escribir_md(ctx, "eda_gini", g); escribir_md(ctx, "eda_gini_semanal", gs)
        e, eg = tabla_entropia(d, crudos, umbral)
        escribir_md(ctx, "eda_entropia", e); escribir_md(ctx, "eda_entropia_grupos", eg)
        tasas = tasa_por_categoria(d, crudos)
        escribir_md(ctx, "eda_tasas", tasas, dec=4)
        hist, hist_tipo = historial_p1(d)
        escribir_md(ctx, "eda_historial", hist); escribir_md(ctx, "eda_historial_tipo", hist_tipo, dec=4)
        escribir_md(ctx, "eda_fuga_saldos", fuga_saldos(crudos["PaySim"], ctx.cfg["calidad"]["tolerancia_saldo"]))

        fig_monto(ctx, d); fig_monto_grupos(ctx, d); fig_categorias(ctx, d, crudos, umbral)
        fig_tasas(ctx, tasas); fig_lorenz(ctx, d, g); fig_semanas(ctx, gs, eg); fig_tiempo(ctx, d)
        fig_hora(ctx, d); fig_historial(ctx, hist); fig_fuga(ctx, p)
        corr = fig_corr(ctx, p)
        escribir_md(ctx, "eda_corr_paysim", corr.reset_index().rename(columns={"index": "variable"}), dec=2)
        escribir_md(ctx, "eda_faltantes_familias", fig_faltantes(ctx, crudos["IEEE-CIS"]))
        escribir_json(ctx, "eda_cifras", {
            "paysim_fraude_tipos": d[(d.fuente == "PaySim") & (d.es_fraude == 1)].codigo_tipo.value_counts().to_dict(),
            "paysim_marcadas_regla": int(crudos["PaySim"].isFlaggedFraud.sum()),
            "paysim_fraudes_marcados": int(((crudos["PaySim"].isFlaggedFraud == 1) & (crudos["PaySim"].isFraud == 1)).sum()),
        })
