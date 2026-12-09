"""Estilo común de las figuras. Colores que también se distinguen en escala de grises
(azul oscuro / naranja claro) y, cuando hay más de una serie, estilos de línea o tramas distintos."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COLOR_FUENTE = {"PaySim": "#257de0", "IEEE-CIS": "#f47230", "ULB": "#00b894"}
LINEA_FUENTE = {"PaySim": "-", "IEEE-CIS": "--", "ULB": ":"}
COLOR_CLASE = {0: "#1f4e8c", 1: "#f47230"}       # legítima: azul oscuro, fraude: naranja (claro en grises)
NOMBRE_CLASE = {0: "Legítima", 1: "Fraude"}
TRAMA_CLASE = {0: "", 1: "///"}
GRIS = "#666666"

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6,
    "axes.edgecolor": "#888888", "axes.labelcolor": "#191919",
    "legend.frameon": False, "lines.linewidth": 2,
    "axes.axisbelow": True, "figure.constrained_layout.use": True,
})


def guardar(fig, ctx, nombre: str) -> None:
    fig.savefig(ctx.img / f"{nombre}.png")
    plt.close(fig)
