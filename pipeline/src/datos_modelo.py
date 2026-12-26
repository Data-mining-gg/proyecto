"""Tabla de PaySim que usan los pasos de E3 (reglas y clasificación).

Une la tabla limpia (tipo, etiqueta, cuenta, tiempo) con las variables que dejó la reducción de E2
(monto, hora y perfil histórico del destino). No vuelve a calcular nada que aprenda de los datos.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .comun import Contexto

COLS_LIMPIO = ["id_transaccion_origen", "codigo_tipo", "es_fraude", "es_marcada_por_regla",
               "dia_relativo", "hora_del_dia", "hora_absoluta", "cuenta_perfil", "particion", "monto",
               "monto_en_tope"]
# perfil histórico del destino que calcula la limpieza de E2 (solo con transacciones anteriores)
COLS_HISTORIA = ["n_previas", "z_monto", "supera_max_historico", "horas_desde_previa", "sin_historial"]


def tabla_paysim(ctx: Contexto) -> pd.DataFrame:
    """Una fila por transacción de PaySim, ordenada en el tiempo.

    Las variables son las que E2 dejó para PaySim con el perfil completo. Se toman de las tablas
    limpias y no de reducido_paysim porque en la muestra del repo hay tan pocos fraudes que la
    chi-cuadrada descarta todo y el modo de muestra se quedaría sin variables.
    """
    limpio = ctx.cargar("limpio_paysim")[COLS_LIMPIO]
    integ = ctx.cargar("limpio_integrado")
    hist = integ.loc[integ["fuente_key"] == 1, ["id_transaccion_origen", *COLS_HISTORIA]]
    d = limpio.merge(hist, on="id_transaccion_origen", how="inner", validate="one_to_one")
    assert len(d) == len(limpio), "la unión con el perfil histórico perdió filas"
    # orden temporal estable: la validación y la partición dependen de él
    d = d.sort_values(["hora_absoluta", "id_transaccion_origen"], kind="mergesort").reset_index(drop=True)
    d["es_fraude"] = d["es_fraude"].astype("int64")
    d["es_marcada_por_regla"] = d["es_marcada_por_regla"].fillna(0).astype("int64")
    for c in ("sin_historial", "supera_max_historico"):
        d[c] = d[c].astype("float")
    return d


def variables_modelo(d: pd.DataFrame) -> pd.DataFrame:
    """Variables de entrada. Solo transformaciones fijas (sin parámetros aprendidos), así que no hay fuga."""
    X = pd.DataFrame(index=d.index)
    X["log_monto"] = np.log1p(d["monto"])
    X["codigo_tipo"] = d["codigo_tipo"].astype("string")
    X["hora_del_dia"] = d["hora_del_dia"].astype(float)
    X["monto_en_tope"] = d["monto_en_tope"].astype(float)
    X["n_previas"] = d["n_previas"].astype(float)
    # z puede llegar a 1e5 cuando la cuenta casi no varía: se comprime con signo·log(1+|z|)
    X["z_monto"] = np.sign(d["z_monto"]) * np.log1p(d["z_monto"].abs())
    X["supera_max_historico"] = d["supera_max_historico"].astype(float)
    X["horas_desde_previa"] = d["horas_desde_previa"].astype(float)
    X["sin_historial"] = d["sin_historial"].astype(float)
    return X


NUMERICAS = ["log_monto", "hora_del_dia", "monto_en_tope", "n_previas", "z_monto",
             "supera_max_historico", "horas_desde_previa", "sin_historial"]
CATEGORICAS = ["codigo_tipo"]

NOMBRES = {
    "log_monto": "Monto (log)",
    "codigo_tipo": "Tipo de transacción",
    "hora_del_dia": "Hora del día",
    "monto_en_tope": "Monto en el tope del simulador",
    "n_previas": "Transacciones previas del destino",
    "z_monto": "Desviación del monto vs. historial del destino",
    "supera_max_historico": "Supera el máximo previo del destino",
    "horas_desde_previa": "Horas desde la transacción previa del destino",
    "sin_historial": "Destino sin historial",
}
