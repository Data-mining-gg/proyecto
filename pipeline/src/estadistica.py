"""Medidas estadísticas usadas en el EDA y en la verificación antes/después."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def descriptiva(x: pd.Series) -> dict:
    """Localización, variabilidad y forma de una variable numérica."""
    x = pd.to_numeric(x, errors="coerce").dropna().astype(float)
    if len(x) == 0:
        return {"n": 0}
    q = x.quantile([0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99])
    media = x.mean()
    moda = x.round(2).mode()
    mad = (x - x.median()).abs().median()
    return {
        "n": len(x),
        "media": media,
        "mediana": q[0.5],
        "moda": moda.iloc[0] if len(moda) else np.nan,
        "media_recortada_10": stats.trim_mean(x, 0.10),
        "p01": q[0.01], "p05": q[0.05], "q1": q[0.25], "q3": q[0.75], "p95": q[0.95], "p99": q[0.99],
        "min": x.min(), "max": x.max(), "rango": x.max() - x.min(),
        "varianza": x.var(), "desv_est": x.std(), "iqr": q[0.75] - q[0.25], "mad": mad,
        "cv": x.std() / media if media else np.nan,
        "asimetria": stats.skew(x), "curtosis": stats.kurtosis(x),
        "media/mediana": media / q[0.5] if q[0.5] else np.nan,
        "desv/iqr": x.std() / (q[0.75] - q[0.25]) if q[0.75] > q[0.25] else np.nan,
    }


def gini(x) -> float:
    """G = sum_i sum_j |xi - xj| / (2 n^2 media), calculado con la forma ordenada equivalente."""
    x = np.sort(np.asarray(pd.Series(x).dropna(), dtype=float))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return np.nan
    i = np.arange(1, n + 1)
    return float(2 * np.sum(i * x) / (n * x.sum()) - (n + 1) / n)


def lorenz(x) -> tuple[np.ndarray, np.ndarray]:
    x = np.sort(np.asarray(pd.Series(x).dropna(), dtype=float))
    acum = np.concatenate([[0], np.cumsum(x)]) / x.sum()
    pobl = np.linspace(0, 1, len(acum))
    return pobl, acum


def participacion_top(x, frac: float = 0.10) -> float:
    x = np.sort(np.asarray(pd.Series(x).dropna(), dtype=float))[::-1]
    k = max(1, int(np.ceil(frac * len(x))))
    return float(x[:k].sum() / x.sum())


def entropia(s: pd.Series) -> dict:
    p = s.value_counts(normalize=True, dropna=False)
    p = p[p > 0]
    h = float(-(p * np.log2(p)).sum())
    k = len(p)
    return {"K": k, "moda": str(p.index[0]), "prop_moda": float(p.iloc[0]), "H_bits": h,
            "H_norm": h / np.log2(k) if k > 1 else 0.0}


def agrupar_raras(s: pd.Series, umbral: float, etiqueta: str = "OTROS") -> pd.Series:
    s = s.astype("string").fillna("FALTANTE")
    frec = s.value_counts(normalize=True)
    raras = frec[frec < umbral].index
    return s.where(~s.isin(raras), etiqueta)


def wilson(k, n, z: float = 1.96):
    k, n = np.asarray(k, float), np.asarray(n, float)
    p = np.where(n > 0, k / np.maximum(n, 1), np.nan)
    den = 1 + z ** 2 / n
    centro = (p + z ** 2 / (2 * n)) / den
    medio = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return np.clip(centro - medio, 0, 1), np.clip(centro + medio, 0, 1)


def cramer_v(tabla: pd.DataFrame) -> tuple[float, float, float, float]:
    """chi2, p, V de Cramér y proporción de celdas con frecuencia esperada < 5."""
    tabla = tabla.loc[tabla.sum(axis=1) > 0, tabla.sum(axis=0) > 0]
    if tabla.shape[0] < 2 or tabla.shape[1] < 2:
        return np.nan, np.nan, np.nan, np.nan
    chi2, p, _, esperadas = stats.chi2_contingency(tabla, correction=False)
    n = tabla.to_numpy().sum()
    v = np.sqrt(chi2 / (n * (min(tabla.shape) - 1)))
    return float(chi2), float(p), float(v), float((esperadas < 5).mean())
