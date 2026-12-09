| aspecto | PaySim | IEEE-CIS | ULB |
|---|---|---|---|
| Población | 6,362,620 transacciones (744 pasos) | 590,540 transacciones de train | 284,807 transacciones |
| Método | Conglomerados: 1 de cada 10 cuentas destino (crc32 de nameDest) con todas sus transacciones | Conglomerados: 1 de cada 10 tarjetas (crc32 de card1) con todas sus transacciones; identity filtrada por TransactionID | Sin muestreo (cabe completa en BigQuery) |
| Tamaño en staging | 635,146 | 70,537 | 283,726 (sin duplicados) |
| Semilla | No aplica: crc32 es determinista (misma cuenta, misma decisión) | No aplica: crc32 es determinista | — |
| Submuestreo o sobremuestreo por desbalance | No en E2: se hará en el modelado, solo con entrenamiento | No en E2 | No en E2 |
