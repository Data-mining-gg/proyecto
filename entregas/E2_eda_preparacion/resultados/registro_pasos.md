| paso | filas_entrada | filas_salida | detalle | segundos |
|---|---|---|---|---|
| ingesta | 990,490 | 990,490 | {'staging': {'paysim_muestra': 'archivo local', 'ieee_transaction_muestra': 'archivo local', 'ieee_identity_muestra': 'archivo local', 'ulb_creditcard': 'archivo local'}, 'paysim': 635146, 'ieee': 70537, 'ulb': 284807} | 8.000 |
| eda | 990,490 | 990,490 | — | 12.300 |
| calidad | 990,490 | 990,490 | — | 2.500 |
| limpieza | 990,490 | 989,409 | — | 5.900 |
| reduccion | 989,409 | 989,409 | {'PaySim': 9, 'IEEE-CIS': 260, 'ULB': 28} | 141.100 |
| muestreo | 989,409 | 989,409 | — | 24.500 |
| verificacion | 990,490 | 989,409 | — | 3.600 |
| carga | 989,409 | 989,409 | {'dim_fuente': 4, 'dim_fecha': 4368, 'dim_tipo_transaccion': 11, 'dim_cuenta': 988781, 'hechos_transaccion': 989409} | 20.300 |
