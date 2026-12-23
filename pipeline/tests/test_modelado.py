"""Pruebas de E3 (D1): particiones sin fuga, grano único, reproducibilidad con semilla y rangos válidos.

Las que usan datos reales leen las salidas del modo de muestra; si no existen se saltan
(correr antes `python run_pipeline.py --sample`).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import TimeSeriesSplit

from src.clasificacion import construir, metricas, umbral_fpr, umbral_media
from src.comun import RAIZ, Contexto, cargar_config
from src.datos_modelo import tabla_paysim, variables_modelo
from src.ingesta import perfil_historico
from src.reglas import construir_items, cortes_monto, minar, one_hot

CFG = cargar_config(RAIZ / "config.yaml")
SEMILLA = CFG["semilla"]


@pytest.fixture(scope="module")
def muestra() -> pd.DataFrame:
    ctx = Contexto(CFG, "muestra", "local")
    try:
        return tabla_paysim(ctx)
    except FileNotFoundError:
        pytest.skip("faltan las salidas del modo de muestra: corre `python run_pipeline.py --sample`")


def datos_sinteticos(n=3000, semilla=0):
    rng = np.random.default_rng(semilla)
    d = pd.DataFrame({
        "monto": rng.lognormal(10, 1.5, n),
        "codigo_tipo": rng.choice(["TRANSFER", "CASH_OUT", "PAYMENT"], n),
        "hora_del_dia": rng.integers(0, 24, n),
        "monto_en_tope": 0,
        "n_previas": rng.integers(0, 10, n),
        "z_monto": rng.normal(0, 2, n),
        "supera_max_historico": rng.integers(0, 2, n).astype(float),
        "horas_desde_previa": rng.integers(1, 100, n).astype(float),
        "sin_historial": rng.integers(0, 2, n).astype(float),
    })
    y = ((d.codigo_tipo == "TRANSFER") & (d.sin_historial == 1) & (rng.random(n) < 0.3)).astype(int).to_numpy()
    return d, y


# ------------------------------------------------------------------ 1. particiones sin fuga
def test_particion_temporal_sin_traslape(muestra):
    tr = muestra[muestra.particion == "entrenamiento"]
    te = muestra[muestra.particion == "prueba"]
    assert len(tr) and len(te)
    assert tr.hora_absoluta.max() <= te.hora_absoluta.min()
    assert not set(tr.id_transaccion_origen) & set(te.id_transaccion_origen)


def test_folds_de_validacion_miran_solo_al_pasado(muestra):
    tr = muestra[muestra.particion == "entrenamiento"].reset_index(drop=True)
    for a, b in TimeSeriesSplit(n_splits=CFG["modelado"]["clasificacion"]["folds"]).split(tr):
        assert tr.hora_absoluta.iloc[a].max() <= tr.hora_absoluta.iloc[b].min()


def test_perfil_historico_no_ve_el_futuro():
    """Cambiar el monto de la última transacción de una cuenta no cambia el perfil de las anteriores."""
    d = pd.DataFrame({"fuente_key": 1, "cuenta_perfil": ["A"] * 5 + ["B"] * 3,
                      "hora_absoluta": [1, 2, 3, 4, 5, 1, 2, 3],
                      "id_transaccion_origen": [f"t{i}" for i in range(8)],
                      "monto": [10.0, 20, 30, 40, 50, 5, 5, 5]})
    antes = perfil_historico(d)
    d2 = d.copy()
    d2.loc[4, "monto"] = 1e9
    despues = perfil_historico(d2)
    pd.testing.assert_frame_equal(antes.iloc[:4], despues.iloc[:4])
    assert antes.loc[0, "sin_historial"] and antes.loc[0, "n_previas"] == 0


def test_variables_sin_etiqueta_ni_saldos(muestra):
    X = variables_modelo(muestra)
    prohibidas = {"es_fraude", "isFraud", "saldo_origen_antes", "saldo_origen_despues", "es_marcada_por_regla"}
    assert not prohibidas & set(X.columns)


# ------------------------------------------------------------------ 2. grano único
def test_grano_una_fila_por_transaccion(muestra):
    assert muestra.id_transaccion_origen.is_unique
    limpio = Contexto(CFG, "muestra", "local").cargar("limpio_paysim")
    assert len(muestra) == len(limpio)


# ------------------------------------------------------------------ 3. reproducibilidad con semilla
@pytest.mark.parametrize("nombre,params", [("arbol", {"max_depth": 4, "min_samples_leaf": 20}),
                                          ("boosting", {"learning_rate": 0.1, "max_leaf_nodes": 15}),
                                          ("logistica", {"C": 0.1})])
def test_modelos_reproducibles(nombre, params):
    d, y = datos_sinteticos()
    X = variables_modelo(d)
    p1 = construir(nombre, params, SEMILLA).fit(X, y).predict_proba(X)[:, 1]
    p2 = construir(nombre, params, SEMILLA).fit(X, y).predict_proba(X)[:, 1]
    np.testing.assert_array_equal(p1, p2)


def test_reglas_reproducibles():
    d, y = datos_sinteticos()
    d["es_fraude"] = y
    en_tr = pd.Series(np.arange(len(d)) < 2400)
    oh = one_hot(construir_items(d, cortes_monto(d.monto, en_tr)))
    _, r1 = minar(oh, 0.01, 0.1, 3)
    _, r2 = minar(oh, 0.01, 0.1, 3)
    pd.testing.assert_frame_equal(r1.reset_index(drop=True), r2.reset_index(drop=True))
    assert len(r1) > 0


# ------------------------------------------------------------------ 4. rangos válidos de las salidas
def test_metricas_en_rango():
    d, y = datos_sinteticos()
    s = np.random.default_rng(1).random(len(y)) + y * 0.5
    m = metricas(y, s, d.monto.to_numpy(), 0.8)
    for k in ("precision", "recall", "f1", "recall_monto", "fpr", "roc_auc", "pr_auc", "tasa_alerta"):
        assert 0 <= m[k] <= 1, k
    assert m["tp"] + m["fp"] + m["fn"] + m["tn"] == len(y)


@pytest.mark.parametrize("fpr_max", [0.0, 0.001, 0.005, 0.05])
def test_umbral_respeta_el_tope_de_falsos_positivos(fpr_max):
    d, y = datos_sinteticos()
    s = np.random.default_rng(2).random(len(y))
    u = umbral_fpr(y, s, fpr_max)
    assert ((s >= u) & (y == 0)).sum() / (y == 0).sum() <= fpr_max


def test_umbral_con_empates_no_marca_de_mas():
    y = np.array([0] * 100 + [1] * 5)
    s = np.zeros(105)                       # un modelo constante (línea base trivial)
    u = umbral_fpr(y, s, 0.005)
    assert (s >= u).sum() == 0


def test_revision_humana_dentro_del_tope():
    s = np.random.default_rng(3).random(10_000)
    u_alta = 0.99
    u_media = umbral_media(s, u_alta, 0.03)
    assert u_media <= u_alta
    assert ((s >= u_media) & (s < u_alta)).mean() <= 0.03


def test_probabilidades_del_modelo_en_rango(muestra):
    X = variables_modelo(muestra)
    y = muestra.es_fraude.to_numpy()
    p = construir("logistica", {"C": 0.1}, SEMILLA).fit(X, y).predict_proba(X)[:, 1]
    assert np.all((p >= 0) & (p <= 1)) and not np.isnan(p).any()
