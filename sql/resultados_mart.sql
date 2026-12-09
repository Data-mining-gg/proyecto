-- Cada bloque lleva su nombre en "-- resultado:". Todas agregan, así que no regresan millones de filas.

-- resultado: mart_p1_historial
SELECT
  s.nombre_fuente,
  CASE WHEN p.n_previas = 0 THEN '0 previas'
       WHEN p.n_previas < 5 THEN '1 a 4'
       ELSE '5 o más' END                                      AS historial,
  COUNT(*)                                                     AS transacciones,
  SUM(p.es_fraude)                                             AS fraudes,
  AVG(p.es_fraude)                                             AS tasa_fraude,
  AVG(IF(p.z_monto_vs_historial > 3, 1, 0))                    AS prop_z_mayor_3,
  AVG(IF(p.supera_max_historico, 1, 0))                        AS prop_supera_max
FROM fraude_mart.vw_p1_desviacion_vs_historial AS p
JOIN fraude_dw.dim_fuente AS s USING (fuente_key)
GROUP BY 1, 2
ORDER BY 1, 2;

-- resultado: mart_p1_desviacion
SELECT
  s.nombre_fuente,
  p.z_monto_vs_historial > 3                                   AS z_mayor_3,
  COUNT(*)                                                     AS transacciones,
  SUM(p.es_fraude)                                             AS fraudes,
  AVG(p.es_fraude)                                             AS tasa_fraude
FROM fraude_mart.vw_p1_desviacion_vs_historial AS p
JOIN fraude_dw.dim_fuente AS s USING (fuente_key)
WHERE p.n_previas >= 2 AND p.z_monto_vs_historial IS NOT NULL
GROUP BY 1, 2
ORDER BY 1, 2;

-- resultado: mart_p2
SELECT
  nombre_fuente, es_sintetica, categoria_conformada, agrupa_fuente, agrupa_categoria,
  transacciones, fraudes, tasa_fraude, monto_medio_fraude, monto_medio_legitimo
FROM fraude_mart.vw_p2_perfil_fraude_por_fuente
ORDER BY es_sintetica, agrupa_fuente DESC, nombre_fuente, agrupa_categoria DESC, categoria_conformada;

-- resultado: mart_p3_totales
SELECT *
FROM fraude_mart.vw_p3_costo_por_decil_monto
WHERE decil_monto IS NULL
ORDER BY nombre_fuente, categoria_conformada;

-- resultado: mart_p3_deciles_paysim
SELECT decil_monto, transacciones, fraudes, monto_fraude, monto_fraude_capturado_regla,
       falsos_positivos_regla, costo_esperado_regla
FROM fraude_mart.vw_p3_costo_por_decil_monto
WHERE nombre_fuente = 'PaySim' AND categoria_conformada = 'TRANSFERENCIA' AND decil_monto IS NOT NULL
ORDER BY decil_monto;

-- resultado: mart_p4
SELECT *
FROM fraude_mart.vw_p4_estabilidad_semanal
ORDER BY nombre_fuente, semana_relativa;
