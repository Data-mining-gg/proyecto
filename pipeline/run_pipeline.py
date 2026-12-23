"""Pipeline del proyecto: de staging al DW poblado (E2) y modelado (E3)."""
from __future__ import annotations

import os

# Limitar los hilos de numpy/scikit-learn (BLAS) antes de importarlos: sin esto usan todos los núcleos
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse
import logging
import random
import sys
import time

import numpy as np

from src import backend as be_mod
from src.comun import RAIZ, Contexto, cargar_config, guardar_registro_pasos

PASOS = ["ingesta", "eda", "calidad", "limpieza", "reduccion", "muestreo", "verificacion", "carga",
         "reglas", "clasificacion"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default=str(RAIZ / "config.yaml"))
    ap.add_argument("--backend", choices=["local", "bigquery"])
    ap.add_argument("--perfil", choices=["completo", "muestra"], default="completo")
    ap.add_argument("--sample", action="store_true", help="atajo de --perfil muestra --backend local")
    ap.add_argument("--pasos", nargs="+", choices=PASOS, default=PASOS)
    args = ap.parse_args()
    if args.sample:
        args.perfil, args.backend = "muestra", "local"

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    cfg = cargar_config(args.config)
    ctx = Contexto(cfg=cfg, perfil=args.perfil, backend=args.backend or cfg["backend"])
    random.seed(cfg["semilla"])
    np.random.seed(cfg["semilla"])
    logging.getLogger("pipeline").info("backend=%s perfil=%s pasos=%s", ctx.backend, ctx.perfil, args.pasos)

    t0 = time.time()
    necesita_backend = {"ingesta", "carga"} & set(args.pasos)
    be = be_mod.crear_backend(ctx) if necesita_backend else None
    try:
        for nombre in PASOS:
            if nombre not in args.pasos:
                continue
            modulo = __import__(f"src.{nombre}", fromlist=["correr"])
            modulo.correr(ctx, be)
    finally:
        guardar_registro_pasos(ctx)
        if be is not None:
            be.cerrar()
    logging.getLogger("pipeline").info("Listo en %.1f min", (time.time() - t0) / 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
