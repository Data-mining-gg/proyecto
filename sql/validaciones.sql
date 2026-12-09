SELECT 'filas en hechos_transaccion' AS validacion, COUNT(*) AS valor, -1 AS esperado
FROM fraude_dw.hechos_transaccion
UNION ALL
SELECT 'filas en dim_fecha', COUNT(*), -1 FROM fraude_dw.dim_fecha
UNION ALL
SELECT 'filas en dim_tipo_transaccion', COUNT(*), -1 FROM fraude_dw.dim_tipo_transaccion
UNION ALL
SELECT 'filas en dim_cuenta', COUNT(*), -1 FROM fraude_dw.dim_cuenta
UNION ALL
SELECT 'filas en dim_fuente', COUNT(*), -1 FROM fraude_dw.dim_fuente
UNION ALL
-- grano: una fila por (fuente, transacción)
SELECT 'grano: filas - combinaciones distintas de llave',
  COUNT(*) - COUNT(DISTINCT CONCAT(CAST(fuente_key AS STRING), '|', id_transaccion_origen)), 0
FROM fraude_dw.hechos_transaccion
UNION ALL
SELECT 'llaves nulas en hechos',
  COUNTIF(id_transaccion_origen IS NULL OR fuente_key IS NULL OR fecha_key IS NULL OR tipo_key IS NULL
          OR cuenta_origen_key IS NULL OR cuenta_destino_key IS NULL), 0
FROM fraude_dw.hechos_transaccion
UNION ALL
SELECT 'huérfanas: fecha_key', COUNT(*), 0
FROM fraude_dw.hechos_transaccion AS h LEFT JOIN fraude_dw.dim_fecha AS d USING (fecha_key)
WHERE d.fecha_key IS NULL
UNION ALL
SELECT 'huérfanas: tipo_key', COUNT(*), 0
FROM fraude_dw.hechos_transaccion AS h LEFT JOIN fraude_dw.dim_tipo_transaccion AS d USING (tipo_key)
WHERE d.tipo_key IS NULL
UNION ALL
SELECT 'huérfanas: fuente_key', COUNT(*), 0
FROM fraude_dw.hechos_transaccion AS h LEFT JOIN fraude_dw.dim_fuente AS d USING (fuente_key)
WHERE d.fuente_key IS NULL
UNION ALL
SELECT 'huérfanas: cuenta_origen_key', COUNT(*), 0
FROM fraude_dw.hechos_transaccion AS h
LEFT JOIN fraude_dw.dim_cuenta AS d ON d.cuenta_key = h.cuenta_origen_key
WHERE d.cuenta_key IS NULL
UNION ALL
SELECT 'huérfanas: cuenta_destino_key', COUNT(*), 0
FROM fraude_dw.hechos_transaccion AS h
LEFT JOIN fraude_dw.dim_cuenta AS d ON d.cuenta_key = h.cuenta_destino_key
WHERE d.cuenta_key IS NULL
UNION ALL
-- la versión SCD2 a la que apunta el hecho estaba vigente ese día
SELECT 'SCD2: versión de cuenta origen fuera de vigencia', COUNT(*), 0
FROM fraude_dw.hechos_transaccion AS h
JOIN fraude_dw.dim_fecha AS f USING (fecha_key)
JOIN fraude_dw.dim_cuenta AS c ON c.cuenta_key = h.cuenta_origen_key
WHERE c.cuenta_key <> 0 AND NOT f.dia_relativo BETWEEN c.valido_desde_dia AND c.valido_hasta_dia
UNION ALL
SELECT 'SCD2: versión de cuenta destino fuera de vigencia', COUNT(*), 0
FROM fraude_dw.hechos_transaccion AS h
JOIN fraude_dw.dim_fecha AS f USING (fecha_key)
JOIN fraude_dw.dim_cuenta AS c ON c.cuenta_key = h.cuenta_destino_key
WHERE c.cuenta_key <> 0 AND NOT f.dia_relativo BETWEEN c.valido_desde_dia AND c.valido_hasta_dia
UNION ALL
SELECT 'SCD2: cuentas con más de una versión actual', COUNT(*), 0
FROM (
  SELECT fuente_key, id_cuenta_natural
  FROM fraude_dw.dim_cuenta
  WHERE es_version_actual
  GROUP BY fuente_key, id_cuenta_natural
  HAVING COUNT(*) > 1
)
UNION ALL
SELECT 'llaves sustitutas repetidas en dim_cuenta', COUNT(*) - COUNT(DISTINCT cuenta_key), 0
FROM fraude_dw.dim_cuenta
UNION ALL
SELECT 'rango: monto negativo', COUNTIF(monto < 0), 0 FROM fraude_dw.hechos_transaccion
UNION ALL
SELECT 'rango: es_fraude fuera de {0,1}', COUNTIF(es_fraude NOT IN (0, 1)), 0 FROM fraude_dw.hechos_transaccion
UNION ALL
SELECT 'rango: hora fuera de 0-23', COUNTIF(hora_del_dia NOT BETWEEN 0 AND 23), 0 FROM fraude_dw.dim_fecha
UNION ALL
SELECT 'rango: num_transacciones distinto de 1', COUNTIF(num_transacciones <> 1), 0 FROM fraude_dw.hechos_transaccion
