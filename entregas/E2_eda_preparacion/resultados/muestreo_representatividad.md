| fuente | variable | prueba | poblacion | muestra | estadistico | p | n_poblacion | n_muestra | lectura |
|---|---|---|---|---|---|---|---|---|---|
| PaySim | monto | Kolmogorov-Smirnov | mediana 74,871.94 | mediana 74,571.28 | 0.0014 | 0.2341 | 6,362,620 | 635,146 | diferencia despreciable |
| PaySim | tipo | chi-cuadrada (V de Cramér) | CASH_OUT: 0.352 | CASH_OUT: 0.352 | 0.0005 | 0.7686 | 6,362,620 | 635,146 | diferencia despreciable |
| PaySim | hora_del_dia | chi-cuadrada (V de Cramér) | 18: 0.102 | 18: 0.102 | 0.0015 | 0.8763 | 6,362,620 | 635,146 | diferencia despreciable |
| PaySim | es_fraude | chi-cuadrada (V de Cramér) | tasa 0.00129 | tasa 0.00131 | 0.0002 | 0.6142 | 6,362,620 | 635,146 | diferencia despreciable |
| IEEE-CIS | monto | Kolmogorov-Smirnov | mediana 68.77 | mediana 75.00 | 0.0161 | 1.4586e-14 | 590,540 | 70,537 | revisar (significativa por el tamaño de n) |
| IEEE-CIS | tipo | chi-cuadrada (V de Cramér) | W: 0.745 | W: 0.793 | 0.0408 | 1.6943e-237 | 590,540 | 70,537 | revisar (significativa por el tamaño de n) |
| IEEE-CIS | hora_del_dia | chi-cuadrada (V de Cramér) | 19: 0.071 | 19: 0.071 | 0.0110 | 2.7707e-08 | 590,540 | 70,537 | revisar (significativa por el tamaño de n) |
| IEEE-CIS | es_fraude | chi-cuadrada (V de Cramér) | tasa 0.03499 | tasa 0.03190 | 0.0052 | 2.2057e-05 | 590,540 | 70,537 | diferencia despreciable (significativa por el tamaño de n) |
