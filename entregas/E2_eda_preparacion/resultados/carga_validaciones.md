| validacion | valor | esperado | cumple |
|---|---|---|---|
| filas en hechos_transaccion | 989,409 | informativo | sí |
| filas en dim_fecha | 4,368 | informativo | sí |
| filas en dim_tipo_transaccion | 11 | informativo | sí |
| filas en dim_cuenta | 988,781 | informativo | sí |
| filas en dim_fuente | 4 | informativo | sí |
| grano: filas - combinaciones distintas de llave | 0 | 0 | sí |
| llaves nulas en hechos | 0 | 0 | sí |
| huérfanas: fecha_key | 0 | 0 | sí |
| huérfanas: tipo_key | 0 | 0 | sí |
| huérfanas: fuente_key | 0 | 0 | sí |
| huérfanas: cuenta_origen_key | 0 | 0 | sí |
| huérfanas: cuenta_destino_key | 0 | 0 | sí |
| SCD2: versión de cuenta origen fuera de vigencia | 0 | 0 | sí |
| SCD2: versión de cuenta destino fuera de vigencia | 0 | 0 | sí |
| SCD2: cuentas con más de una versión actual | 0 | 0 | sí |
| llaves sustitutas repetidas en dim_cuenta | 0 | 0 | sí |
| rango: monto negativo | 0 | 0 | sí |
| rango: es_fraude fuera de {0,1} | 0 | 0 | sí |
| rango: hora fuera de 0-23 | 0 | 0 | sí |
| rango: num_transacciones distinto de 1 | 0 | 0 | sí |
