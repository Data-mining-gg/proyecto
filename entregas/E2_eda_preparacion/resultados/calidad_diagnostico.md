| fuente | problema | variable | afectadas | total | proporcion | deteccion | nota |
|---|---|---|---|---|---|---|---|
| PaySim | faltantes | 11 variables originales | 0 | 6,986,606 | 0.0000 | conteo de NaN por celda | 0 variables con al menos un faltante |
| IEEE-CIS | faltantes | 434 variables originales | 14,140,299 | 30,613,058 | 0.4619 | conteo de NaN por celda | 382 variables con al menos un faltante |
| ULB | faltantes | 31 variables originales | 0 | 8,829,017 | 0.0000 | conteo de NaN por celda | 0 variables con al menos un faltante |
| IEEE-CIS | faltantes estructurales | id_01-id_38, DeviceType, DeviceInfo | 56,441 | 70,537 | 0.8002 | transacción sin fila en train_identity | no son datos perdidos: Vesta solo registra identity para una parte de las transacciones |
| IEEE-CIS | faltantes > 90 % | dist2, D6, D7, D12, D13, D14, id_03, id_04, id_07, id_08, id_18, id_21, id_22, id_23, id_24, id_25, id_26, id_27 | 18 | 434 | 0.0415 | proporción de NaN por columna | conteo en variables, no en filas |
| IEEE-CIS | faltantes | addr1, addr2 | 5,336 | 70,537 | 0.0756 | NaN en addr1 | tasa de fraude 0.110 contra 0.025 |
| IEEE-CIS | faltantes | P_emaildomain | 11,136 | 70,537 | 0.1579 | NaN |  |
| IEEE-CIS | faltantes | card2 | 560 | 70,537 | 0.0079 | NaN |  |
| IEEE-CIS | faltantes | card3 | 183 | 70,537 | 0.0026 | NaN |  |
| IEEE-CIS | faltantes | card4 | 184 | 70,537 | 0.0026 | NaN |  |
| IEEE-CIS | faltantes | card5 | 1,113 | 70,537 | 0.0158 | NaN |  |
| IEEE-CIS | faltantes | card6 | 183 | 70,537 | 0.0026 | NaN |  |
| PaySim | ceros estructurales | oldbalanceDest, newbalanceDest | 214,574 | 635,146 | 0.3378 | destino comercio (M) con saldos en 0 | los comercios no tienen saldo en el simulador |
| ULB | ceros | Amount | 1,825 | 284,807 | 0.0064 | Amount = 0 | 27 fraudes; probables verificaciones de tarjeta |
| PaySim | duplicados exactos | todas | 0 | 635,146 | 0.0000 | filas idénticas |  |
| PaySim | duplicados de llave natural | step + nameOrig + nameDest | 0 | 635,146 | 0.0000 | llave repetida |  |
| PaySim | cuenta origen repetida | nameOrig | 202 | 635,146 | 0.0003 | nameOrig con más de una fila | confirma lo de E1: casi no hay historial por cuenta origen |
| IEEE-CIS | duplicados de llave natural | TransactionID | 0 | 70,537 | 0.0000 | llave repetida |  |
| IEEE-CIS | duplicados exactos | todas salvo TransactionID | 0 | 70,537 | 0.0000 | filas idénticas |  |
| ULB | duplicados exactos | las 31 columnas | 1,081 | 284,807 | 0.0038 | filas idénticas | 19 de ellas son fraude |
| PaySim | atípicos (IQR 1.5) | amount | 33,994 | 635,146 | 0.0535 | Q1 - 1.5 IQR, Q3 + 1.5 IQR | z robusto > 3.5: 46,056; tasa de fraude entre atípicos IQR: 0.0116 |
| IEEE-CIS | atípicos (IQR 1.5) | TransactionAmt | 7,245 | 70,537 | 0.1027 | Q1 - 1.5 IQR, Q3 + 1.5 IQR | z robusto > 3.5: 7,692; tasa de fraude entre atípicos IQR: 0.0451 |
| ULB | atípicos (IQR 1.5) | Amount | 31,904 | 284,807 | 0.1120 | Q1 - 1.5 IQR, Q3 + 1.5 IQR | z robusto > 3.5: 46,571; tasa de fraude entre atípicos IQR: 0.0029 |
| PaySim | valor tope | amount = 10,000,000 | 279 | 635,146 | 0.0004 | monto exactamente en 10 millones | 28 fraudes; ningún fraude pasa de 10 M, así que es un tope del simulador |
| PaySim | inconsistencia de saldos | oldbalanceOrg - amount != newbalanceOrig | 506,837 | 635,146 | 0.7980 | diferencia mayor a 0.01 | conocido en PaySim; además los saldos filtran la etiqueta |
| PaySim | regla fija casi vacía | isFlaggedFraud | 1 | 635,146 | 1.5744e-06 | isFlaggedFraud = 1 |  |
| PaySim | rango | step | 0 | 635,146 | 0.0000 | step fuera de 1 a 744 |  |
| PaySim | rango | amount <= 0 | 0 | 635,146 | 0.0000 | monto no positivo |  |
| IEEE-CIS | rango | TransactionAmt <= 0 | 0 | 70,537 | 0.0000 | monto no positivo |  |
| IEEE-CIS | rango | D4, D11, D15 | 3 | 70,537 | 4.2531e-05 | valores D negativos | las D son diferencias de días anonimizadas; Vesta no documenta su rango |
| IEEE-CIS | inconsistencia de categorías | P_emaildomain, R_emaildomain | 134 | 70,537 | 0.0019 | valores únicos revisados a mano | 'gmail' sin dominio; 56 dominios que son ~10 proveedores (hotmail.com, hotmail.es, live.com.mx, outlook.com...) |
| IEEE-CIS | llave aproximada | card1 + addr1 | 5,336 | 70,537 | 0.0756 | addr1 faltante en la llave de cuenta | la cuenta queda como card1-NA |
| IEEE-CIS | llaves que no coinciden | train_identity -> train_transaction | 0 | 14,096 | 0.0000 | identity sin transacción | todas las filas de identity tienen su transacción |
| ULB | rango | Amount < 0 | 0 | 284,807 | 0.0000 | monto negativo |  |
