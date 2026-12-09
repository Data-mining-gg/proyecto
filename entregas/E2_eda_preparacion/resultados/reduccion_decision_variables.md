| fuente | variable | tipo | faltantes | v_cramer | p_holm | rho_objetivo | tecnicas | decision | justificacion |
|---|---|---|---|---|---|---|---|---|---|
| PaySim | step | — | — | — | — | — | ninguna (rol fijo) | conservar (tiempo) | Va al DW como dim_fecha (dia_relativo, hora_del_dia) |
| PaySim | type | — | — | — | — | — | ninguna (rol fijo) | conservar (dimensión) | Va al DW como dim_tipo_transaccion |
| PaySim | nameOrig | — | — | — | — | — | ninguna (rol fijo) | conservar (llave) | Va al DW como dim_cuenta (rol origen) |
| PaySim | nameDest | — | — | — | — | — | ninguna (rol fijo) | conservar (llave) | Va al DW como dim_cuenta (rol destino) |
| PaySim | isFraud | — | — | — | — | — | ninguna (rol fijo) | conservar (etiqueta) | Va al DW como hechos.es_fraude |
| PaySim | isFlaggedFraud | — | — | — | — | — | ninguna (rol fijo) | conservar (línea base de P3) | Va al DW como hechos.es_marcada_por_regla |
| PaySim | amount | numérica | 0.000 | 0.031 | 1.410e-100 | 0.028 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 1.4e-100, V = 0.031; no es redundante con ninguna conservada |
| PaySim | oldbalanceOrg | numérica | 0.000 | 0.035 | 5.878e-133 | 0.031 | χ² + V de Cramér + Spearman + PCA | descartar (fuga) | Fuga: en el fraude el monto es igual al saldo de origen y la cuenta queda en 0 (Fig. 10); el saldo refleja la respuesta. El autor de PaySim pide no usarla |
| PaySim | newbalanceOrig | numérica | 0.000 | 0.022 | 3.128e-55 | -0.023 | χ² + V de Cramér + Spearman + PCA | descartar (fuga) | Fuga: en el fraude el monto es igual al saldo de origen y la cuenta queda en 0 (Fig. 10); el saldo refleja la respuesta. El autor de PaySim pide no usarla |
| PaySim | oldbalanceDest | numérica | 0.000 | 0.014 | 1.810e-20 | -0.015 | χ² + V de Cramér + Spearman + PCA | descartar (fuga) | Fuga: en el fraude el monto es igual al saldo de origen y la cuenta queda en 0 (Fig. 10); el saldo refleja la respuesta. El autor de PaySim pide no usarla |
| PaySim | newbalanceDest | numérica | 0.000 | 0.008 | 1.497e-07 | -0.007 | χ² + V de Cramér + Spearman + PCA | descartar (fuga) | Fuga: en el fraude el monto es igual al saldo de origen y la cuenta queda en 0 (Fig. 10); el saldo refleja la respuesta. El autor de PaySim pide no usarla |
| PaySim | hora_del_dia | numérica | 0.000 | 0.021 | 4.906e-45 | -0.014 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 4.9e-45, V = 0.021; no es redundante con ninguna conservada |
| PaySim | monto_en_tope | binaria | 0.000 | 0.012 | 1.210e-17 | 0.012 | χ² + V de Cramér | conservar | p Holm = 1.2e-17, V = 0.012 |
| PaySim | es_destino_comercio | binaria | 0.000 | 0.020 | 2.565e-45 | -0.020 | χ² + V de Cramér | conservar | p Holm = 2.6e-45, V = 0.020 |
| PaySim | n_previas | numérica | 0.000 | 0.011 | 7.097e-14 | -0.013 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 7.1e-14, V = 0.011; no es redundante con ninguna conservada |
| PaySim | z_monto | numérica | 0.500 | 0.015 | 4.121e-23 | 0.015 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 4.1e-23, V = 0.015; no es redundante con ninguna conservada |
| PaySim | supera_max_historico | binaria | 0.428 | 0.017 | 2.417e-30 | 0.018 | χ² + V de Cramér | conservar | p Holm = 2.4e-30, V = 0.017 |
| PaySim | horas_desde_previa | numérica | 0.428 | 0.014 | 1.810e-20 | 0.009 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 1.8e-20, V = 0.014; no es redundante con ninguna conservada |
| PaySim | sin_historial | binaria | 0.000 | 0.013 | 3.100e-19 | 0.013 | χ² + V de Cramér | conservar | p Holm = 3.1e-19, V = 0.013 |
| IEEE-CIS | TransactionID | — | — | — | — | — | ninguna (rol fijo) | conservar (llave) | Va al DW como hechos.id_transaccion_origen |
| IEEE-CIS | TransactionDT | — | — | — | — | — | ninguna (rol fijo) | conservar (tiempo) | Va al DW como dim_fecha |
| IEEE-CIS | ProductCD | — | — | — | — | — | ninguna (rol fijo) | conservar (dimensión) | Va al DW como dim_tipo_transaccion |
| IEEE-CIS | isFraud | — | — | — | — | — | ninguna (rol fijo) | conservar (etiqueta) | Va al DW como hechos.es_fraude |
| IEEE-CIS | card1 | — | — | — | — | — | ninguna (rol fijo) | conservar (llave) | Va al DW como dim_cuenta (card1 + addr1) |
| IEEE-CIS | TransactionAmt | numérica | 0.000 | 0.036 | 5.048e-13 | 0.009 | χ² + V de Cramér + Spearman | conservar | p Holm = 5e-13, V = 0.036; no es redundante con ninguna conservada |
| IEEE-CIS | card2 | numérica | 0.008 | 0.086 | 6.228e-86 | -0.013 | χ² + V de Cramér + Spearman | conservar | p Holm = 6.2e-86, V = 0.086; no es redundante con ninguna conservada |
| IEEE-CIS | card3 | numérica | 0.003 | 0.131 | 9.138e-210 | 0.112 | χ² + V de Cramér + Spearman | conservar | p Holm = 9.1e-210, V = 0.131; no es redundante con ninguna conservada |
| IEEE-CIS | card4 | categórica | 0.000 | 0.071 | 8.948e-58 | — | χ² + V de Cramér | conservar | p Holm = 8.9e-58, V = 0.071 |
| IEEE-CIS | card5 | numérica | 0.016 | 0.060 | 3.827e-40 | -0.028 | χ² + V de Cramér + Spearman | conservar | p Holm = 3.8e-40, V = 0.060; no es redundante con ninguna conservada |
| IEEE-CIS | card6 | categórica | 0.000 | 0.099 | 7.619e-119 | — | χ² + V de Cramér | conservar | p Holm = 7.6e-119, V = 0.099 |
| IEEE-CIS | addr1 | numérica | 0.076 | 0.115 | 4.873e-158 | 0.004 | χ² + V de Cramér + Spearman | conservar | p Holm = 4.9e-158, V = 0.115; no es redundante con ninguna conservada |
| IEEE-CIS | addr2 | numérica | 0.076 | 0.116 | 1.776e-164 | -0.025 | χ² + V de Cramér + Spearman | conservar | p Holm = 1.8e-164, V = 0.116; no es redundante con ninguna conservada |
| IEEE-CIS | dist1 | numérica | 0.573 | 0.050 | 7.112e-27 | 0.010 | χ² + V de Cramér + Spearman | conservar | p Holm = 7.1e-27, V = 0.050; no es redundante con ninguna conservada |
| IEEE-CIS | P_emaildomain | categórica | 0.000 | 0.061 | 1.714e-38 | — | χ² + V de Cramér | conservar | p Holm = 1.7e-38, V = 0.061 |
| IEEE-CIS | R_emaildomain | categórica | 0.000 | 0.135 | 5.183e-219 | — | χ² + V de Cramér | conservar | p Holm = 5.2e-219, V = 0.135 |
| IEEE-CIS | C1 | numérica | 0.000 | 0.067 | 2.124e-52 | 0.054 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.1e-52, V = 0.067; no es redundante con ninguna conservada |
| IEEE-CIS | C2 | numérica | 0.000 | 0.067 | 2.725e-53 | 0.060 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.7e-53, V = 0.067; no es redundante con ninguna conservada |
| IEEE-CIS | C3 | numérica | 0.000 | 0.011 | 1.000 | -0.011 | χ² + V de Cramér + Spearman | descartar | Asociación con el fraude por debajo del criterio (p Holm = 1, V = 0.011) |
| IEEE-CIS | C4 | numérica | 0.000 | 0.287 | 0.000 | 0.125 | χ² + V de Cramér + Spearman | conservar | p Holm = 0, V = 0.287; no es redundante con ninguna conservada |
| IEEE-CIS | C5 | numérica | 0.000 | 0.056 | 5.093e-38 | -0.106 | χ² + V de Cramér + Spearman | conservar | p Holm = 5.1e-38, V = 0.056; no es redundante con ninguna conservada |
| IEEE-CIS | C6 | numérica | 0.000 | 0.041 | 2.782e-19 | 0.030 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.8e-19, V = 0.041; no es redundante con ninguna conservada |
| IEEE-CIS | C7 | numérica | 0.000 | 0.274 | 0.000 | 0.120 | χ² + V de Cramér + Spearman | conservar | p Holm = 0, V = 0.274; no es redundante con ninguna conservada |
| IEEE-CIS | C8 | numérica | 0.000 | 0.166 | 0.000 | 0.118 | χ² + V de Cramér + Spearman | conservar | p Holm = 0, V = 0.166; no es redundante con ninguna conservada |
| IEEE-CIS | C9 | numérica | 0.000 | 0.035 | 5.559e-14 | -0.068 | χ² + V de Cramér + Spearman | conservar | p Holm = 5.6e-14, V = 0.035; no es redundante con ninguna conservada |
| IEEE-CIS | C10 | numérica | 0.000 | 0.163 | 0.000 | 0.119 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | C11 | numérica | 0.000 | 0.059 | 8.802e-42 | 0.058 | χ² + V de Cramér + Spearman | conservar | p Holm = 8.8e-42, V = 0.059; no es redundante con ninguna conservada |
| IEEE-CIS | C12 | numérica | 0.000 | 0.278 | 0.000 | 0.116 | χ² + V de Cramér + Spearman | conservar | p Holm = 0, V = 0.278; no es redundante con ninguna conservada |
| IEEE-CIS | C13 | numérica | 0.000 | 0.056 | 3.323e-35 | -0.072 | χ² + V de Cramér + Spearman | conservar | p Holm = 3.3e-35, V = 0.056; no es redundante con ninguna conservada |
| IEEE-CIS | C14 | numérica | 0.000 | 0.027 | 1.242e-07 | -0.062 | χ² + V de Cramér + Spearman | conservar | p Holm = 1.2e-07, V = 0.027; no es redundante con ninguna conservada |
| IEEE-CIS | D1 | numérica | 0.002 | 0.079 | 2.754e-74 | -0.062 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con D2, que tiene mayor V de Cramér |
| IEEE-CIS | D2 | numérica | 0.468 | 0.096 | 7.948e-109 | -0.125 | χ² + V de Cramér + Spearman | conservar | p Holm = 7.9e-109, V = 0.096; no es redundante con ninguna conservada |
| IEEE-CIS | D3 | numérica | 0.438 | 0.092 | 2.035e-99 | -0.126 | χ² + V de Cramér + Spearman | conservar | p Holm = 2e-99, V = 0.092; no es redundante con ninguna conservada |
| IEEE-CIS | D4 | numérica | 0.278 | 0.055 | 1.649e-32 | -0.032 | χ² + V de Cramér + Spearman | conservar | p Holm = 1.6e-32, V = 0.055; no es redundante con ninguna conservada |
| IEEE-CIS | D5 | numérica | 0.513 | 0.099 | 3.224e-117 | -0.139 | χ² + V de Cramér + Spearman | conservar | p Holm = 3.2e-117, V = 0.099; no es redundante con ninguna conservada |
| IEEE-CIS | D8 | numérica | 0.896 | 0.147 | 4.507e-258 | -0.186 | χ² + V de Cramér + Spearman | conservar | p Holm = 4.5e-258, V = 0.147; no es redundante con ninguna conservada |
| IEEE-CIS | D9 | numérica | 0.896 | 0.111 | 2.158e-146 | -0.012 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.2e-146, V = 0.111; no es redundante con ninguna conservada |
| IEEE-CIS | D10 | numérica | 0.118 | 0.074 | 2.473e-65 | -0.064 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.5e-65, V = 0.074; no es redundante con ninguna conservada |
| IEEE-CIS | D11 | numérica | 0.443 | 0.068 | 4.361e-52 | -0.031 | χ² + V de Cramér + Spearman | conservar | p Holm = 4.4e-52, V = 0.068; no es redundante con ninguna conservada |
| IEEE-CIS | D15 | numérica | 0.140 | 0.093 | 3.887e-100 | -0.064 | χ² + V de Cramér + Spearman | conservar | p Holm = 3.9e-100, V = 0.093; no es redundante con ninguna conservada |
| IEEE-CIS | M1 | categórica | 0.000 | 0.057 | 1.648e-38 | — | χ² + V de Cramér | conservar | p Holm = 1.6e-38, V = 0.057 |
| IEEE-CIS | M2 | categórica | 0.000 | 0.060 | 3.229e-43 | — | χ² + V de Cramér | conservar | p Holm = 3.2e-43, V = 0.060 |
| IEEE-CIS | M3 | categórica | 0.000 | 0.061 | 7.714e-45 | — | χ² + V de Cramér | conservar | p Holm = 7.7e-45, V = 0.061 |
| IEEE-CIS | M4 | categórica | 0.000 | 0.113 | 1.896e-152 | — | χ² + V de Cramér | conservar | p Holm = 1.9e-152, V = 0.113 |
| IEEE-CIS | M5 | categórica | 0.000 | 0.031 | 3.633e-11 | — | χ² + V de Cramér | conservar | p Holm = 3.6e-11, V = 0.031 |
| IEEE-CIS | M6 | categórica | 0.000 | 0.098 | 1.586e-116 | — | χ² + V de Cramér | conservar | p Holm = 1.6e-116, V = 0.098 |
| IEEE-CIS | M7 | categórica | 0.000 | 0.047 | 1.027e-25 | — | χ² + V de Cramér | conservar | p Holm = 1e-25, V = 0.047 |
| IEEE-CIS | M8 | categórica | 0.000 | 0.046 | 1.368e-24 | — | χ² + V de Cramér | conservar | p Holm = 1.4e-24, V = 0.046 |
| IEEE-CIS | M9 | categórica | 0.000 | 0.045 | 4.119e-24 | — | χ² + V de Cramér | conservar | p Holm = 4.1e-24, V = 0.045 |
| IEEE-CIS | V1 | binaria | 0.443 | 0.056 | 1.277e-37 | 8.809e-04 | χ² + V de Cramér | conservar | p Holm = 1.3e-37, V = 0.056 |
| IEEE-CIS | V2 | numérica | 0.443 | 0.057 | 6.224e-38 | 0.009 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.057. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V3 | numérica | 0.443 | 0.069 | 1.775e-57 | 0.068 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.069. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V4 | numérica | 0.443 | 0.057 | 3.413e-38 | 0.008 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.057. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V5 | numérica | 0.443 | 0.068 | 5.724e-55 | 0.035 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.068. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V6 | numérica | 0.443 | 0.057 | 5.128e-38 | 0.010 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.057. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V7 | numérica | 0.443 | 0.068 | 8.377e-55 | 0.063 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.068. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V8 | numérica | 0.443 | 0.056 | 1.144e-37 | 0.004 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.056. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V9 | numérica | 0.443 | 0.064 | 4.418e-49 | 0.052 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.064. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V10 | numérica | 0.443 | 0.056 | 1.277e-37 | -0.089 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V11, que tiene mayor V de Cramér |
| IEEE-CIS | V11 | numérica | 0.443 | 0.057 | 3.905e-38 | -0.090 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.057. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V12 | numérica | 0.119 | 0.104 | 5.254e-132 | -0.009 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.104. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V13 | numérica | 0.119 | 0.081 | 3.977e-78 | -0.011 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.081. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V14 | binaria | 0.119 | 0.042 | 9.236e-21 | 0.003 | χ² + V de Cramér | conservar | p Holm = 9.2e-21, V = 0.042 |
| IEEE-CIS | V15 | numérica | 0.119 | 0.121 | 3.646e-173 | 0.125 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C7, que tiene mayor V de Cramér |
| IEEE-CIS | V16 | numérica | 0.119 | 0.121 | 1.323e-169 | 0.125 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C7, que tiene mayor V de Cramér |
| IEEE-CIS | V17 | numérica | 0.119 | 0.139 | 1.021e-225 | 0.121 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V18 | numérica | 0.119 | 0.135 | 1.460e-213 | 0.121 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V19 | numérica | 0.119 | 0.048 | 7.112e-27 | 0.032 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.048. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V20 | numérica | 0.119 | 0.049 | 8.625e-29 | 0.035 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.049. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V21 | numérica | 0.119 | 0.114 | 2.342e-155 | 0.119 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V22 | numérica | 0.119 | 0.114 | 2.549e-152 | 0.119 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V23 | numérica | 0.119 | 0.073 | 1.268e-63 | 0.068 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.073. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V24 | numérica | 0.119 | 0.063 | 4.154e-47 | 0.054 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.063. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V25 | numérica | 0.119 | 0.060 | 2.710e-43 | 0.004 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.060. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V26 | numérica | 0.119 | 0.054 | 1.793e-34 | 0.006 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.054. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V27 | numérica | 0.119 | 0.042 | 5.465e-20 | -0.005 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.042. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V28 | numérica | 0.119 | 0.042 | 5.465e-20 | -0.005 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V27, que tiene mayor V de Cramér |
| IEEE-CIS | V29 | numérica | 0.119 | 0.044 | 4.268e-22 | -0.108 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V30, que tiene mayor V de Cramér |
| IEEE-CIS | V30 | numérica | 0.119 | 0.046 | 1.224e-24 | -0.109 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.046. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V31 | numérica | 0.119 | 0.110 | 6.444e-141 | 0.113 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C4, que tiene mayor V de Cramér |
| IEEE-CIS | V32 | numérica | 0.119 | 0.109 | 1.416e-137 | 0.113 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C4, que tiene mayor V de Cramér |
| IEEE-CIS | V33 | numérica | 0.119 | 0.123 | 3.102e-179 | 0.129 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V52, que tiene mayor V de Cramér |
| IEEE-CIS | V34 | numérica | 0.119 | 0.128 | 3.929e-193 | 0.135 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V52, que tiene mayor V de Cramér |
| IEEE-CIS | V35 | numérica | 0.278 | 0.032 | 6.666e-12 | -0.025 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.032. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V36 | numérica | 0.278 | 0.038 | 4.051e-17 | -0.029 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.038. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V37 | numérica | 0.278 | 0.087 | 3.326e-92 | 0.106 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.087. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V38 | numérica | 0.278 | 0.103 | 1.613e-127 | 0.126 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.103. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V39 | numérica | 0.278 | 0.142 | 3.892e-233 | 0.132 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V40 | numérica | 0.278 | 0.153 | 5.201e-274 | 0.132 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V41 | binaria | 0.278 | 0.015 | 0.021 | -0.002 | χ² + V de Cramér | descartar | Asociación con el fraude por debajo del criterio (p Holm = 0.021, V = 0.015) |
| IEEE-CIS | V42 | numérica | 0.278 | 0.110 | 1.487e-143 | 0.127 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V43 | numérica | 0.278 | 0.124 | 3.394e-183 | 0.127 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V44 | numérica | 0.278 | 0.107 | 5.227e-138 | 0.131 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.107. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V45 | numérica | 0.278 | 0.111 | 2.630e-148 | 0.138 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.111. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V46 | numérica | 0.278 | 0.065 | 6.139e-50 | 0.076 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.065. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V47 | numérica | 0.278 | 0.074 | 4.160e-66 | 0.088 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.074. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V48 | numérica | 0.278 | 0.017 | 0.003 | -0.115 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.95 con V91, que tiene mayor V de Cramér |
| IEEE-CIS | V49 | numérica | 0.278 | 0.021 | 5.650e-05 | -0.115 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V91, que tiene mayor V de Cramér |
| IEEE-CIS | V50 | numérica | 0.278 | 0.103 | 8.468e-125 | 0.124 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con C4, que tiene mayor V de Cramér |
| IEEE-CIS | V51 | numérica | 0.278 | 0.146 | 5.599e-255 | 0.141 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con C7, que tiene mayor V de Cramér |
| IEEE-CIS | V52 | numérica | 0.278 | 0.149 | 1.458e-261 | 0.139 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.149. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V53 | numérica | 0.122 | 0.056 | 1.058e-37 | -0.008 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.056. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V54 | numérica | 0.122 | 0.062 | 1.988e-46 | -0.008 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.062. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V55 | numérica | 0.122 | 0.070 | 7.359e-58 | 0.056 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.070. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V56 | numérica | 0.122 | 0.073 | 3.079e-63 | 0.061 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.073. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V57 | numérica | 0.122 | 0.125 | 5.665e-187 | 0.112 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C7, que tiene mayor V de Cramér |
| IEEE-CIS | V58 | numérica | 0.122 | 0.125 | 4.526e-185 | 0.112 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C7, que tiene mayor V de Cramér |
| IEEE-CIS | V59 | numérica | 0.122 | 0.111 | 1.128e-142 | 0.112 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V60 | numérica | 0.122 | 0.122 | 2.698e-173 | 0.117 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V61 | numérica | 0.122 | 0.077 | 2.644e-70 | 0.047 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.077. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V62 | numérica | 0.122 | 0.078 | 5.479e-73 | 0.053 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.078. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V63 | numérica | 0.122 | 0.108 | 1.317e-139 | 0.108 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.95 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V64 | numérica | 0.122 | 0.119 | 6.812e-168 | 0.113 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V65 | binaria | 0.122 | 0.049 | 2.703e-28 | 0.003 | χ² + V de Cramér | conservar | p Holm = 2.7e-28, V = 0.049 |
| IEEE-CIS | V66 | numérica | 0.122 | 0.084 | 2.732e-85 | 0.027 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.084. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V67 | numérica | 0.122 | 0.093 | 1.914e-103 | 0.042 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.093. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V68 | binaria | 0.122 | 0.049 | 2.311e-28 | -0.004 | χ² + V de Cramér | conservar | p Holm = 2.3e-28, V = 0.049 |
| IEEE-CIS | V69 | numérica | 0.122 | 0.050 | 9.286e-30 | -0.105 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V70, que tiene mayor V de Cramér |
| IEEE-CIS | V70 | numérica | 0.122 | 0.052 | 8.430e-32 | -0.106 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.052. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V71 | numérica | 0.122 | 0.123 | 7.757e-181 | 0.110 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C4, que tiene mayor V de Cramér |
| IEEE-CIS | V72 | numérica | 0.122 | 0.123 | 3.852e-180 | 0.110 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C4, que tiene mayor V de Cramér |
| IEEE-CIS | V73 | numérica | 0.122 | 0.121 | 2.710e-175 | 0.118 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V52, que tiene mayor V de Cramér |
| IEEE-CIS | V74 | numérica | 0.122 | 0.130 | 4.398e-201 | 0.125 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V52, que tiene mayor V de Cramér |
| IEEE-CIS | V75 | numérica | 0.141 | 0.059 | 1.425e-41 | -0.009 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.059. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V76 | numérica | 0.141 | 0.052 | 4.061e-32 | -0.015 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.052. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V77 | numérica | 0.141 | 0.087 | 4.148e-92 | 0.084 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.087. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V78 | numérica | 0.141 | 0.093 | 1.599e-103 | 0.094 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.093. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V79 | numérica | 0.141 | 0.158 | 2.662e-298 | 0.132 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con C7, que tiene mayor V de Cramér |
| IEEE-CIS | V80 | numérica | 0.141 | 0.135 | 4.556e-212 | 0.121 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V81 | numérica | 0.141 | 0.149 | 4.228e-257 | 0.122 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V82 | numérica | 0.141 | 0.061 | 4.670e-44 | 0.036 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.061. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V83 | numérica | 0.141 | 0.070 | 1.926e-59 | 0.049 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.070. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V84 | numérica | 0.141 | 0.110 | 2.901e-144 | 0.116 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V85 | numérica | 0.141 | 0.126 | 1.484e-185 | 0.117 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V86 | numérica | 0.141 | 0.099 | 2.324e-119 | 0.100 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.099. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V87 | numérica | 0.141 | 0.105 | 3.794e-133 | 0.111 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.105. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V88 | binaria | 0.141 | 0.049 | 4.656e-28 | -0.029 | χ² + V de Cramér | conservar | p Holm = 4.7e-28, V = 0.049 |
| IEEE-CIS | V89 | numérica | 0.141 | 0.042 | 5.497e-20 | -0.005 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V27, que tiene mayor V de Cramér |
| IEEE-CIS | V90 | numérica | 0.141 | 0.043 | 4.074e-21 | -0.110 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V91, que tiene mayor V de Cramér |
| IEEE-CIS | V91 | numérica | 0.141 | 0.045 | 8.533e-24 | -0.110 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.045. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V92 | numérica | 0.141 | 0.139 | 2.802e-230 | 0.119 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con C4, que tiene mayor V de Cramér |
| IEEE-CIS | V93 | numérica | 0.141 | 0.147 | 3.322e-260 | 0.120 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con C4, que tiene mayor V de Cramér |
| IEEE-CIS | V94 | binaria | 0.141 | 0.136 | 1.441e-223 | 0.148 | χ² + V de Cramér | conservar | p Holm = 1.4e-223, V = 0.136 |
| IEEE-CIS | V95 | numérica | 5.245e-04 | 0.112 | 1.885e-135 | 0.097 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V126, que tiene mayor V de Cramér |
| IEEE-CIS | V96 | numérica | 5.245e-04 | 0.037 | 3.933e-16 | 0.034 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V127, que tiene mayor V de Cramér |
| IEEE-CIS | V97 | numérica | 5.245e-04 | 0.082 | 2.077e-80 | 0.079 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.082. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V98 | numérica | 5.245e-04 | 0.048 | 1.955e-23 | 0.044 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V129, que tiene mayor V de Cramér |
| IEEE-CIS | V99 | numérica | 5.245e-04 | 0.004 | 1.000 | -0.012 | χ² + V de Cramér + Spearman | descartar | Asociación con el fraude por debajo del criterio (p Holm = 1, V = 0.004) |
| IEEE-CIS | V100 | numérica | 5.245e-04 | 0.049 | 2.672e-14 | 0.032 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V131, que tiene mayor V de Cramér |
| IEEE-CIS | V101 | numérica | 5.245e-04 | 0.113 | 1.593e-142 | 0.108 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V132, que tiene mayor V de Cramér |
| IEEE-CIS | V102 | numérica | 5.245e-04 | 0.123 | 6.186e-138 | 0.112 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V133, que tiene mayor V de Cramér |
| IEEE-CIS | V103 | numérica | 5.245e-04 | 0.123 | 4.153e-156 | 0.117 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V134, que tiene mayor V de Cramér |
| IEEE-CIS | V104 | numérica | 5.245e-04 | 0.033 | 7.101e-08 | 0.031 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V135, que tiene mayor V de Cramér |
| IEEE-CIS | V105 | numérica | 5.245e-04 | 0.081 | 1.913e-56 | 0.038 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V136, que tiene mayor V de Cramér |
| IEEE-CIS | V106 | numérica | 5.245e-04 | 0.051 | 1.375e-20 | 0.040 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V137, que tiene mayor V de Cramér |
| IEEE-CIS | V107 | binaria | 5.245e-04 | 0.004 | 1.000 | 0.002 | χ² + V de Cramér | descartar | Asociación con el fraude por debajo del criterio (p Holm = 1, V = 0.004) |
| IEEE-CIS | V108 | numérica | 5.245e-04 | 0.062 | 2.953e-45 | 0.061 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.062. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V109 | numérica | 5.245e-04 | 0.045 | 4.608e-24 | 0.045 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.045. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V110 | numérica | 5.245e-04 | 0.054 | 1.069e-34 | 0.054 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.054. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V111 | numérica | 5.245e-04 | 0.106 | 4.748e-136 | 0.102 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.106. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V112 | numérica | 5.245e-04 | 0.079 | 8.798e-76 | 0.079 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.079. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V113 | numérica | 5.245e-04 | 0.098 | 2.168e-115 | 0.095 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.098. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V114 | numérica | 5.245e-04 | 0.059 | 1.959e-41 | 0.059 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.059. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V115 | numérica | 5.245e-04 | 0.041 | 2.630e-19 | 0.041 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.041. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V116 | numérica | 5.245e-04 | 0.048 | 7.977e-27 | 0.048 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.048. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V117 | numérica | 5.245e-04 | 0.024 | 1.791e-06 | 0.022 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.024. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V118 | numérica | 5.245e-04 | 0.021 | 1.040e-04 | 0.020 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.021. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V119 | numérica | 5.245e-04 | 0.025 | 7.947e-07 | 0.023 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.025. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V120 | numérica | 5.245e-04 | 0.005 | 1.000 | 0.005 | χ² + V de Cramér + Spearman | descartar | Asociación con el fraude por debajo del criterio (p Holm = 1, V = 0.005) |
| IEEE-CIS | V121 | numérica | 5.245e-04 | 0.029 | 1.578e-09 | 0.029 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.029. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V122 | numérica | 5.245e-04 | 0.004 | 1.000 | 0.003 | χ² + V de Cramér + Spearman | descartar | Asociación con el fraude por debajo del criterio (p Holm = 1, V = 0.004) |
| IEEE-CIS | V123 | numérica | 5.245e-04 | 0.062 | 1.506e-45 | 0.063 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.062. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V124 | numérica | 5.245e-04 | 0.033 | 1.473e-12 | 0.035 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.033. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V125 | numérica | 5.245e-04 | 0.048 | 3.493e-27 | 0.049 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.048. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V126 | numérica | 5.245e-04 | 0.344 | 0.000 | 0.094 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.344. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V127 | numérica | 5.245e-04 | 0.039 | 5.786e-18 | 0.035 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.039. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V128 | numérica | 5.245e-04 | 0.072 | 4.013e-62 | 0.077 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V97, que tiene mayor V de Cramér |
| IEEE-CIS | V129 | numérica | 5.245e-04 | 0.172 | 6.055e-111 | 0.044 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.172. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V130 | numérica | 5.245e-04 | 0.005 | 1.000 | -0.010 | χ² + V de Cramér + Spearman | descartar | Asociación con el fraude por debajo del criterio (p Holm = 1, V = 0.005) |
| IEEE-CIS | V131 | numérica | 5.245e-04 | 0.247 | 4.462e-181 | 0.032 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.247. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V132 | numérica | 5.245e-04 | 0.312 | 0.000 | 0.107 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.312. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V133 | numérica | 5.245e-04 | 0.385 | 0.000 | 0.110 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.385. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V134 | numérica | 5.245e-04 | 0.348 | 0.000 | 0.116 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.348. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V135 | numérica | 5.245e-04 | 0.148 | 1.906e-40 | 0.031 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.148. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V136 | numérica | 5.245e-04 | 0.235 | 3.296e-259 | 0.038 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.235. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V137 | numérica | 5.245e-04 | 0.192 | 1.767e-131 | 0.039 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.192. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V138 | numérica | 0.872 | 0.042 | 1.588e-13 | 0.010 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.042. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V139 | numérica | 0.872 | 0.092 | 4.370e-103 | 0.150 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V140, que tiene mayor V de Cramér |
| IEEE-CIS | V140 | numérica | 0.872 | 0.100 | 2.668e-121 | 0.162 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.100. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V141 | numérica | 0.872 | 0.038 | 1.493e-15 | 0.027 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.95 con V162, que tiene mayor V de Cramér |
| IEEE-CIS | V142 | numérica | 0.872 | 0.039 | 2.720e-16 | 0.026 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V162, que tiene mayor V de Cramér |
| IEEE-CIS | V143 | numérica | 0.872 | 0.033 | 1.608e-12 | 0.032 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V165, que tiene mayor V de Cramér |
| IEEE-CIS | V144 | numérica | 0.872 | 0.033 | 9.974e-13 | 0.045 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V145, que tiene mayor V de Cramér |
| IEEE-CIS | V145 | numérica | 0.872 | 0.038 | 1.061e-16 | 0.066 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.038. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V146 | numérica | 0.872 | 0.122 | 1.030e-171 | 0.227 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V147, que tiene mayor V de Cramér |
| IEEE-CIS | V147 | numérica | 0.872 | 0.132 | 5.448e-202 | 0.246 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.132. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V148 | numérica | 0.872 | 0.197 | 0.000 | 0.149 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V149, que tiene mayor V de Cramér |
| IEEE-CIS | V149 | numérica | 0.872 | 0.219 | 0.000 | 0.171 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.219. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V150 | numérica | 0.872 | 0.226 | 6.807e-244 | 0.105 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.226. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V151 | numérica | 0.872 | 0.182 | 0.000 | 0.030 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V152, que tiene mayor V de Cramér |
| IEEE-CIS | V152 | numérica | 0.872 | 0.205 | 0.000 | 0.057 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.205. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V153 | numérica | 0.872 | 0.187 | 0.000 | 0.132 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V149, que tiene mayor V de Cramér |
| IEEE-CIS | V154 | numérica | 0.872 | 0.194 | 0.000 | 0.141 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V149, que tiene mayor V de Cramér |
| IEEE-CIS | V155 | numérica | 0.872 | 0.191 | 0.000 | 0.151 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V149, que tiene mayor V de Cramér |
| IEEE-CIS | V156 | numérica | 0.872 | 0.208 | 0.000 | 0.169 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V149, que tiene mayor V de Cramér |
| IEEE-CIS | V157 | numérica | 0.872 | 0.130 | 7.949e-206 | 0.160 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.130. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V158 | numérica | 0.872 | 0.142 | 2.975e-245 | 0.174 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.95 con V149, que tiene mayor V de Cramér |
| IEEE-CIS | V159 | numérica | 0.872 | 0.097 | 1.000 | -0.073 | χ² + V de Cramér + Spearman | descartar | Asociación con el fraude por debajo del criterio (p Holm = 1, V = 0.097) |
| IEEE-CIS | V160 | numérica | 0.872 | 0.044 | 6.472e-23 | -0.057 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.044. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V161 | numérica | 0.872 | 0.065 | 1.615e-29 | 0.027 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.95 con V162, que tiene mayor V de Cramér |
| IEEE-CIS | V162 | numérica | 0.872 | 0.070 | 5.170e-31 | 0.030 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.070. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V163 | numérica | 0.872 | 0.066 | 3.404e-30 | 0.026 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V162, que tiene mayor V de Cramér |
| IEEE-CIS | V164 | numérica | 0.872 | 0.036 | 4.400e-15 | 0.037 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V165, que tiene mayor V de Cramér |
| IEEE-CIS | V165 | numérica | 0.872 | 0.037 | 3.693e-16 | 0.048 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.037. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V166 | numérica | 0.872 | 0.037 | 2.052e-15 | 0.048 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V145, que tiene mayor V de Cramér |
| IEEE-CIS | V167 | numérica | 0.807 | 0.155 | 2.096e-291 | 0.200 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V202, que tiene mayor V de Cramér |
| IEEE-CIS | V168 | numérica | 0.807 | 0.157 | 6.441e-301 | 0.193 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.157. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V169 | numérica | 0.806 | 0.118 | 2.049e-152 | 0.011 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.118. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V170 | numérica | 0.806 | 0.166 | 0.000 | 0.192 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.166. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V171 | numérica | 0.806 | 0.172 | 0.000 | 0.185 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.172. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V172 | numérica | 0.807 | 0.105 | 8.913e-112 | -0.014 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V205, que tiene mayor V de Cramér |
| IEEE-CIS | V173 | numérica | 0.807 | 0.104 | 7.512e-127 | -0.024 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V206, que tiene mayor V de Cramér |
| IEEE-CIS | V174 | numérica | 0.806 | 0.104 | 2.172e-126 | -0.003 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.95 con V209, que tiene mayor V de Cramér |
| IEEE-CIS | V175 | numérica | 0.806 | 0.105 | 7.502e-124 | -0.005 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V209, que tiene mayor V de Cramér |
| IEEE-CIS | V176 | numérica | 0.807 | 0.167 | 0.000 | 0.207 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.167. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V177 | numérica | 0.807 | 0.195 | 0.000 | 0.226 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V211, que tiene mayor V de Cramér |
| IEEE-CIS | V178 | numérica | 0.807 | 0.208 | 0.000 | 0.230 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V212, que tiene mayor V de Cramér |
| IEEE-CIS | V179 | numérica | 0.807 | 0.197 | 0.000 | 0.229 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V212, que tiene mayor V de Cramér |
| IEEE-CIS | V180 | numérica | 0.806 | 0.150 | 5.450e-232 | 0.130 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V215, que tiene mayor V de Cramér |
| IEEE-CIS | V181 | numérica | 0.807 | 0.133 | 3.320e-202 | 0.119 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V214, que tiene mayor V de Cramér |
| IEEE-CIS | V182 | numérica | 0.807 | 0.145 | 1.036e-219 | 0.133 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V215, que tiene mayor V de Cramér |
| IEEE-CIS | V183 | numérica | 0.807 | 0.138 | 7.757e-211 | 0.131 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V215, que tiene mayor V de Cramér |
| IEEE-CIS | V184 | numérica | 0.806 | 0.149 | 1.387e-260 | 0.147 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V185, que tiene mayor V de Cramér |
| IEEE-CIS | V185 | numérica | 0.806 | 0.151 | 1.097e-266 | 0.148 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.151. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V186 | numérica | 0.807 | 0.224 | 0.000 | 0.309 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.224. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V187 | numérica | 0.807 | 0.224 | 0.000 | 0.310 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.224. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V188 | numérica | 0.806 | 0.244 | 0.000 | 0.223 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V189, que tiene mayor V de Cramér |
| IEEE-CIS | V189 | numérica | 0.806 | 0.247 | 0.000 | 0.233 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.247. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V190 | numérica | 0.807 | 0.232 | 0.000 | 0.324 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.232. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V191 | numérica | 0.807 | 0.170 | 0.000 | 0.208 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.170. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V192 | numérica | 0.807 | 0.174 | 0.000 | 0.215 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.174. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V193 | numérica | 0.807 | 0.171 | 0.000 | 0.209 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.95 con V192, que tiene mayor V de Cramér |
| IEEE-CIS | V194 | numérica | 0.806 | 0.222 | 0.000 | 0.124 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.222. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V195 | numérica | 0.806 | 0.222 | 0.000 | 0.133 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V194, que tiene mayor V de Cramér |
| IEEE-CIS | V196 | numérica | 0.807 | 0.166 | 0.000 | 0.201 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.166. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V197 | numérica | 0.806 | 0.203 | 0.000 | 0.128 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V198, que tiene mayor V de Cramér |
| IEEE-CIS | V198 | numérica | 0.806 | 0.208 | 0.000 | 0.136 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.208. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V199 | numérica | 0.807 | 0.219 | 0.000 | 0.306 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.219. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V200 | numérica | 0.806 | 0.232 | 0.000 | 0.257 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.232. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V201 | numérica | 0.806 | 0.228 | 0.000 | 0.258 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V200, que tiene mayor V de Cramér |
| IEEE-CIS | V202 | numérica | 0.807 | 0.161 | 0.000 | 0.198 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.161. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V203 | numérica | 0.807 | 0.149 | 7.935e-272 | 0.185 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.149. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V204 | numérica | 0.807 | 0.157 | 9.175e-300 | 0.193 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V168, que tiene mayor V de Cramér |
| IEEE-CIS | V205 | numérica | 0.807 | 0.169 | 7.992e-169 | -0.015 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.169. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V206 | numérica | 0.807 | 0.141 | 1.054e-116 | -0.024 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.141. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V207 | numérica | 0.807 | 0.192 | 2.330e-199 | -0.015 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.192. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V208 | numérica | 0.806 | 0.201 | 4.696e-272 | -0.003 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V209, que tiene mayor V de Cramér |
| IEEE-CIS | V209 | numérica | 0.806 | 0.202 | 2.998e-237 | -0.008 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.202. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V210 | numérica | 0.806 | 0.201 | 3.872e-263 | -0.004 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V209, que tiene mayor V de Cramér |
| IEEE-CIS | V211 | numérica | 0.807 | 0.342 | 0.000 | 0.226 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.342. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V212 | numérica | 0.807 | 0.353 | 0.000 | 0.231 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.353. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V213 | numérica | 0.807 | 0.350 | 0.000 | 0.229 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V212, que tiene mayor V de Cramér |
| IEEE-CIS | V214 | numérica | 0.807 | 0.216 | 0.000 | 0.119 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.216. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V215 | numérica | 0.807 | 0.242 | 0.000 | 0.134 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.242. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V216 | numérica | 0.807 | 0.230 | 0.000 | 0.131 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.97 con V215, que tiene mayor V de Cramér |
| IEEE-CIS | V217 | numérica | 0.815 | 0.165 | 0.000 | 0.238 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V263, que tiene mayor V de Cramér |
| IEEE-CIS | V218 | numérica | 0.815 | 0.168 | 0.000 | 0.232 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.168. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V219 | numérica | 0.815 | 0.172 | 0.000 | 0.239 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.172. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V220 | numérica | 0.804 | 0.108 | 5.917e-127 | 0.018 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.108. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V221 | numérica | 0.804 | 0.152 | 1.768e-281 | 0.108 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V222, que tiene mayor V de Cramér |
| IEEE-CIS | V222 | numérica | 0.804 | 0.164 | 0.000 | 0.115 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.164. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V223 | numérica | 0.815 | 0.096 | 8.455e-103 | -0.014 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V266, que tiene mayor V de Cramér |
| IEEE-CIS | V224 | numérica | 0.815 | 0.098 | 1.081e-93 | 0.003 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V267, que tiene mayor V de Cramér |
| IEEE-CIS | V225 | numérica | 0.815 | 0.097 | 3.510e-100 | -0.006 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V268, que tiene mayor V de Cramér |
| IEEE-CIS | V226 | numérica | 0.815 | 0.126 | 1.306e-174 | 0.075 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.126. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V227 | numérica | 0.804 | 0.102 | 3.843e-113 | 0.023 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V271, que tiene mayor V de Cramér |
| IEEE-CIS | V228 | numérica | 0.815 | 0.188 | 0.000 | 0.234 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.188. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V229 | numérica | 0.815 | 0.206 | 0.000 | 0.246 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.206. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V230 | numérica | 0.815 | 0.204 | 0.000 | 0.252 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.204. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V231 | numérica | 0.815 | 0.213 | 0.000 | 0.262 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V273, que tiene mayor V de Cramér |
| IEEE-CIS | V232 | numérica | 0.815 | 0.229 | 0.000 | 0.278 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V274, que tiene mayor V de Cramér |
| IEEE-CIS | V233 | numérica | 0.815 | 0.221 | 0.000 | 0.272 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V274, que tiene mayor V de Cramér |
| IEEE-CIS | V234 | numérica | 0.804 | 0.168 | 2.712e-273 | 0.146 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V277, que tiene mayor V de Cramér |
| IEEE-CIS | V235 | numérica | 0.815 | 0.138 | 3.343e-224 | 0.137 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V276, que tiene mayor V de Cramér |
| IEEE-CIS | V236 | numérica | 0.815 | 0.167 | 0.000 | 0.174 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V277, que tiene mayor V de Cramér |
| IEEE-CIS | V237 | numérica | 0.815 | 0.152 | 6.892e-267 | 0.159 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V277, que tiene mayor V de Cramér |
| IEEE-CIS | V238 | numérica | 0.804 | 0.144 | 2.107e-245 | 0.140 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V239, que tiene mayor V de Cramér |
| IEEE-CIS | V239 | numérica | 0.804 | 0.153 | 6.173e-275 | 0.151 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.153. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V240 | numérica | 0.815 | 0.095 | 1.943e-107 | -0.008 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.095. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V241 | numérica | 0.815 | 0.095 | 1.823e-108 | -0.006 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.095. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V242 | numérica | 0.815 | 0.276 | 0.000 | 0.347 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.276. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V243 | numérica | 0.815 | 0.269 | 0.000 | 0.333 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.269. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V244 | numérica | 0.815 | 0.274 | 0.000 | 0.354 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.274. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V245 | numérica | 0.804 | 0.204 | 0.000 | 0.084 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.204. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V246 | numérica | 0.815 | 0.284 | 0.000 | 0.361 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.284. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V247 | numérica | 0.815 | 0.210 | 0.000 | 0.277 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.210. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V248 | numérica | 0.815 | 0.179 | 0.000 | 0.218 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.179. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V249 | numérica | 0.815 | 0.191 | 0.000 | 0.246 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.191. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V250 | numérica | 0.804 | 0.196 | 0.000 | 0.037 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V251, que tiene mayor V de Cramér |
| IEEE-CIS | V251 | numérica | 0.804 | 0.200 | 0.000 | 0.043 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.200. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V252 | numérica | 0.815 | 0.202 | 0.000 | 0.250 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.202. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V253 | numérica | 0.815 | 0.185 | 0.000 | 0.198 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.185. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V254 | numérica | 0.815 | 0.200 | 0.000 | 0.229 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.200. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V255 | numérica | 0.804 | 0.187 | 0.000 | 0.042 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.95 con V245, que tiene mayor V de Cramér |
| IEEE-CIS | V256 | numérica | 0.804 | 0.190 | 0.000 | 0.050 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V251, que tiene mayor V de Cramér |
| IEEE-CIS | V257 | numérica | 0.815 | 0.302 | 0.000 | 0.341 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.302. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V258 | numérica | 0.815 | 0.304 | 0.000 | 0.329 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.304. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V259 | numérica | 0.804 | 0.192 | 0.000 | 0.114 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.192. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V260 | numérica | 0.815 | 0.113 | 1.781e-153 | 0.041 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.113. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V261 | numérica | 0.815 | 0.124 | 2.825e-185 | 0.088 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.124. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V262 | numérica | 0.815 | 0.123 | 2.743e-183 | 0.075 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.123. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V263 | numérica | 0.815 | 0.170 | 0.000 | 0.235 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.170. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V264 | numérica | 0.815 | 0.163 | 0.000 | 0.231 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V218, que tiene mayor V de Cramér |
| IEEE-CIS | V265 | numérica | 0.815 | 0.163 | 0.000 | 0.236 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V219, que tiene mayor V de Cramér |
| IEEE-CIS | V266 | numérica | 0.815 | 0.165 | 3.407e-162 | -0.014 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.165. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V267 | numérica | 0.815 | 0.211 | 1.990e-242 | 0.004 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.211. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V268 | numérica | 0.815 | 0.187 | 7.048e-197 | -0.006 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.187. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V269 | numérica | 0.815 | 0.103 | 1.138e-96 | -0.015 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.103. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V270 | numérica | 0.804 | 0.196 | 2.637e-264 | 0.019 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V271, que tiene mayor V de Cramér |
| IEEE-CIS | V271 | numérica | 0.804 | 0.201 | 3.836e-258 | 0.023 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.201. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V272 | numérica | 0.804 | 0.200 | 4.365e-272 | 0.024 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V271, que tiene mayor V de Cramér |
| IEEE-CIS | V273 | numérica | 0.815 | 0.359 | 0.000 | 0.260 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.359. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V274 | numérica | 0.815 | 0.379 | 0.000 | 0.277 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.379. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V275 | numérica | 0.815 | 0.369 | 0.000 | 0.270 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V274, que tiene mayor V de Cramér |
| IEEE-CIS | V276 | numérica | 0.815 | 0.222 | 0.000 | 0.137 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.222. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V277 | numérica | 0.815 | 0.259 | 0.000 | 0.174 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.259. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V278 | numérica | 0.815 | 0.241 | 0.000 | 0.159 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V277, que tiene mayor V de Cramér |
| IEEE-CIS | V279 | numérica | 0.000 | 0.092 | 3.697e-87 | 0.085 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V306, que tiene mayor V de Cramér |
| IEEE-CIS | V280 | numérica | 0.000 | 0.081 | 5.359e-81 | 0.079 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.081. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V281 | numérica | 0.002 | 0.110 | 2.919e-134 | 0.092 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.110. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V282 | numérica | 0.002 | 0.095 | 5.503e-108 | 0.105 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V283, que tiene mayor V de Cramér |
| IEEE-CIS | V283 | numérica | 0.002 | 0.113 | 3.942e-155 | 0.117 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.113. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V284 | numérica | 0.000 | 0.058 | 1.296e-36 | 0.052 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V309, que tiene mayor V de Cramér |
| IEEE-CIS | V285 | numérica | 0.000 | 0.008 | 1.000 | 0.002 | χ² + V de Cramér + Spearman | descartar | Asociación con el fraude por debajo del criterio (p Holm = 1, V = 0.008) |
| IEEE-CIS | V286 | numérica | 0.000 | 0.024 | 6.987e-06 | 0.014 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V311, que tiene mayor V de Cramér |
| IEEE-CIS | V287 | numérica | 0.000 | 0.053 | 7.268e-35 | 0.050 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.053. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V288 | numérica | 0.002 | 0.079 | 2.237e-72 | 0.067 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con V315, que tiene mayor V de Cramér |
| IEEE-CIS | V289 | numérica | 0.002 | 0.095 | 2.147e-103 | 0.068 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V315, que tiene mayor V de Cramér |
| IEEE-CIS | V290 | numérica | 0.000 | 0.051 | 2.176e-22 | 0.048 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.051. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V291 | numérica | 0.000 | 0.030 | 2.378e-11 | 0.034 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.030. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V292 | numérica | 0.000 | 0.061 | 3.278e-35 | 0.057 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.061. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V293 | numérica | 0.000 | 0.092 | 1.324e-88 | 0.087 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V316, que tiene mayor V de Cramér |
| IEEE-CIS | V294 | numérica | 0.000 | 0.128 | 2.468e-140 | 0.109 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V317, que tiene mayor V de Cramér |
| IEEE-CIS | V295 | numérica | 0.000 | 0.110 | 5.770e-111 | 0.107 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V318, que tiene mayor V de Cramér |
| IEEE-CIS | V296 | numérica | 0.002 | 0.092 | 9.356e-81 | 0.021 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.092. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V297 | numérica | 0.000 | 0.025 | 1.744e-04 | 0.022 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V319, que tiene mayor V de Cramér |
| IEEE-CIS | V298 | numérica | 0.000 | 0.099 | 9.720e-100 | 0.025 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V320, que tiene mayor V de Cramér |
| IEEE-CIS | V299 | numérica | 0.000 | 0.046 | 4.619e-17 | 0.034 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V321, que tiene mayor V de Cramér |
| IEEE-CIS | V300 | numérica | 0.002 | 0.008 | 1.000 | 0.002 | χ² + V de Cramér + Spearman | descartar | Asociación con el fraude por debajo del criterio (p Holm = 1, V = 0.008) |
| IEEE-CIS | V301 | numérica | 0.002 | 0.023 | 0.003 | 0.020 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.023. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V302 | numérica | 0.000 | 0.029 | 2.360e-10 | 0.105 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V303 | numérica | 0.000 | 0.064 | 1.486e-49 | 0.106 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V304 | numérica | 0.000 | 0.059 | 7.337e-42 | 0.106 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.98 con C8, que tiene mayor V de Cramér |
| IEEE-CIS | V305 | binaria | 0.000 | — | — | — | χ² + V de Cramér | descartar | Asociación con el fraude por debajo del criterio (p Holm = nan, V = nan) |
| IEEE-CIS | V306 | numérica | 0.000 | 0.326 | 5.076e-269 | 0.084 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.326. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V307 | numérica | 0.000 | 0.055 | 2.957e-35 | 0.038 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.055. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V308 | numérica | 0.000 | 0.079 | 1.875e-75 | 0.078 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V280, que tiene mayor V de Cramér |
| IEEE-CIS | V309 | numérica | 0.000 | 0.215 | 5.254e-172 | 0.052 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.215. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V310 | numérica | 0.000 | 0.017 | 0.005 | 0.003 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.017. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V311 | numérica | 0.000 | 0.148 | 4.580e-58 | 0.014 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.148. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V312 | numérica | 0.000 | 0.048 | 1.479e-28 | 0.051 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V287, que tiene mayor V de Cramér |
| IEEE-CIS | V313 | numérica | 0.002 | 0.351 | 0.000 | 0.067 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V315, que tiene mayor V de Cramér |
| IEEE-CIS | V314 | numérica | 0.002 | 0.390 | 0.000 | 0.059 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.390. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V315 | numérica | 0.002 | 0.386 | 0.000 | 0.067 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.386. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V316 | numérica | 0.000 | 0.282 | 1.281e-304 | 0.087 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.282. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V317 | numérica | 0.000 | 0.408 | 0.000 | 0.108 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.408. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V318 | numérica | 0.000 | 0.346 | 0.000 | 0.106 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.346. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V319 | numérica | 0.000 | 0.149 | 1.166e-33 | 0.022 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.149. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V320 | numérica | 0.000 | 0.237 | 4.158e-241 | 0.025 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.237. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V321 | numérica | 0.000 | 0.201 | 1.185e-145 | 0.033 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.201. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V322 | numérica | 0.872 | 0.059 | 5.743e-29 | 0.075 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V331, que tiene mayor V de Cramér |
| IEEE-CIS | V323 | numérica | 0.872 | 0.040 | 1.387e-18 | 0.069 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V332, que tiene mayor V de Cramér |
| IEEE-CIS | V324 | numérica | 0.872 | 0.043 | 7.059e-22 | 0.075 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.99 con V333, que tiene mayor V de Cramér |
| IEEE-CIS | V325 | numérica | 0.872 | 0.034 | 4.553e-11 | -0.008 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V334, que tiene mayor V de Cramér |
| IEEE-CIS | V326 | numérica | 0.872 | 0.040 | 3.008e-08 | -0.003 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V335, que tiene mayor V de Cramér |
| IEEE-CIS | V327 | numérica | 0.872 | 0.035 | 1.089e-09 | -0.011 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V336, que tiene mayor V de Cramér |
| IEEE-CIS | V328 | numérica | 0.872 | 0.045 | 2.406e-18 | 0.055 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V337, que tiene mayor V de Cramér |
| IEEE-CIS | V329 | numérica | 0.872 | 0.071 | 5.613e-52 | 0.087 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 1.00 con V338, que tiene mayor V de Cramér |
| IEEE-CIS | V330 | numérica | 0.872 | 0.063 | 8.389e-40 | 0.075 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V338, que tiene mayor V de Cramér |
| IEEE-CIS | V331 | numérica | 0.872 | 0.102 | 3.224e-54 | 0.079 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.102. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V332 | numérica | 0.872 | 0.046 | 2.872e-25 | 0.076 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.046. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V333 | numérica | 0.872 | 0.048 | 1.625e-27 | 0.080 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.048. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V334 | numérica | 0.872 | 0.042 | 1.040e-04 | -0.008 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.042. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V335 | numérica | 0.872 | 0.074 | 1.049e-10 | -0.003 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.074. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V336 | numérica | 0.872 | 0.050 | 0.003 | -0.010 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.050. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V337 | numérica | 0.872 | 0.068 | 1.203e-24 | 0.055 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.068. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V338 | numérica | 0.872 | 0.085 | 9.434e-47 | 0.084 | χ² + V de Cramér + Spearman + PCA | combinar (PCA) | V = 0.085. Variable anónima de Vesta: entra a las componentes de la familia V |
| IEEE-CIS | V339 | numérica | 0.872 | 0.076 | 2.723e-34 | 0.073 | χ² + V de Cramér + Spearman | descartar (redundante) | \|rho\| = 0.96 con V338, que tiene mayor V de Cramér |
| IEEE-CIS | tiene_identity | binaria | 0.000 | 0.104 | 6.689e-133 | 0.104 | χ² + V de Cramér | conservar | p Holm = 6.7e-133, V = 0.104 |
| IEEE-CIS | id_01 | numérica | 0.800 | 0.122 | 2.488e-178 | -0.112 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.5e-178, V = 0.122; no es redundante con ninguna conservada |
| IEEE-CIS | id_02 | numérica | 0.805 | 0.122 | 6.848e-176 | 0.078 | χ² + V de Cramér + Spearman | conservar | p Holm = 6.8e-176, V = 0.122; no es redundante con ninguna conservada |
| IEEE-CIS | id_05 | numérica | 0.810 | 0.106 | 5.753e-136 | 0.010 | χ² + V de Cramér + Spearman | conservar | p Holm = 5.8e-136, V = 0.106; no es redundante con ninguna conservada |
| IEEE-CIS | id_06 | numérica | 0.810 | 0.114 | 6.275e-157 | -0.064 | χ² + V de Cramér + Spearman | conservar | p Holm = 6.3e-157, V = 0.114; no es redundante con ninguna conservada |
| IEEE-CIS | id_09 | numérica | 0.896 | 0.114 | 9.241e-158 | 0.057 | χ² + V de Cramér + Spearman | conservar | p Holm = 9.2e-158, V = 0.114; no es redundante con ninguna conservada |
| IEEE-CIS | id_10 | numérica | 0.896 | 0.124 | 2.170e-163 | -0.005 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.2e-163, V = 0.124; no es redundante con ninguna conservada |
| IEEE-CIS | id_11 | numérica | 0.805 | 0.122 | 5.262e-96 | 0.026 | χ² + V de Cramér + Spearman | conservar | p Holm = 5.3e-96, V = 0.122; no es redundante con ninguna conservada |
| IEEE-CIS | id_12 | categórica | 0.000 | 0.104 | 1.514e-131 | — | χ² + V de Cramér | conservar | p Holm = 1.5e-131, V = 0.104 |
| IEEE-CIS | id_13 | numérica | 0.827 | 0.112 | 6.761e-150 | -0.032 | χ² + V de Cramér + Spearman | conservar | p Holm = 6.8e-150, V = 0.112; no es redundante con ninguna conservada |
| IEEE-CIS | id_14 | numérica | 0.876 | 0.059 | 2.704e-40 | 0.044 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.7e-40, V = 0.059; no es redundante con ninguna conservada |
| IEEE-CIS | id_15 | categórica | 0.000 | 0.124 | 6.658e-185 | — | χ² + V de Cramér | conservar | p Holm = 6.7e-185, V = 0.124 |
| IEEE-CIS | id_16 | categórica | 0.000 | 0.123 | 1.902e-182 | — | χ² + V de Cramér | conservar | p Holm = 1.9e-182, V = 0.123 |
| IEEE-CIS | id_17 | numérica | 0.806 | 0.132 | 3.578e-212 | 0.119 | χ² + V de Cramér + Spearman | conservar | p Holm = 3.6e-212, V = 0.132; no es redundante con ninguna conservada |
| IEEE-CIS | id_19 | numérica | 0.807 | 0.106 | 1.528e-131 | -0.029 | χ² + V de Cramér + Spearman | conservar | p Holm = 1.5e-131, V = 0.106; no es redundante con ninguna conservada |
| IEEE-CIS | id_20 | numérica | 0.807 | 0.113 | 5.421e-152 | 0.056 | χ² + V de Cramér + Spearman | conservar | p Holm = 5.4e-152, V = 0.113; no es redundante con ninguna conservada |
| IEEE-CIS | id_28 | categórica | 0.000 | 0.116 | 1.430e-160 | — | χ² + V de Cramér | conservar | p Holm = 1.4e-160, V = 0.116 |
| IEEE-CIS | id_29 | categórica | 0.000 | 0.117 | 2.463e-164 | — | χ² + V de Cramér | conservar | p Holm = 2.5e-164, V = 0.117 |
| IEEE-CIS | id_30 | categórica | 0.000 | 0.129 | 4.033e-200 | — | χ² + V de Cramér | conservar | p Holm = 4e-200, V = 0.129 |
| IEEE-CIS | id_31 | categórica | 0.000 | 0.132 | 3.428e-203 | — | χ² + V de Cramér | conservar | p Holm = 3.4e-203, V = 0.132 |
| IEEE-CIS | id_32 | numérica | 0.879 | 0.050 | 6.218e-30 | 0.081 | χ² + V de Cramér + Spearman | conservar | p Holm = 6.2e-30, V = 0.050; no es redundante con ninguna conservada |
| IEEE-CIS | id_33 | categórica | 0.000 | 0.120 | 1.825e-170 | — | χ² + V de Cramér | conservar | p Holm = 1.8e-170, V = 0.120 |
| IEEE-CIS | id_34 | categórica | 0.000 | 0.128 | 1.781e-195 | — | χ² + V de Cramér | conservar | p Holm = 1.8e-195, V = 0.128 |
| IEEE-CIS | id_35 | categórica | 0.000 | 0.130 | 8.390e-203 | — | χ² + V de Cramér | conservar | p Holm = 8.4e-203, V = 0.130 |
| IEEE-CIS | id_36 | categórica | 0.000 | 0.109 | 5.772e-142 | — | χ² + V de Cramér | conservar | p Holm = 5.8e-142, V = 0.109 |
| IEEE-CIS | id_37 | categórica | 0.000 | 0.107 | 2.724e-136 | — | χ² + V de Cramér | conservar | p Holm = 2.7e-136, V = 0.107 |
| IEEE-CIS | id_38 | categórica | 0.000 | 0.115 | 2.587e-160 | — | χ² + V de Cramér | conservar | p Holm = 2.6e-160, V = 0.115 |
| IEEE-CIS | DeviceType | categórica | 0.000 | 0.116 | 1.342e-162 | — | χ² + V de Cramér | conservar | p Holm = 1.3e-162, V = 0.116 |
| IEEE-CIS | DeviceInfo | categórica | 0.000 | 0.125 | 7.187e-186 | — | χ² + V de Cramér | conservar | p Holm = 7.2e-186, V = 0.125 |
| IEEE-CIS | hora_del_dia | numérica | 0.000 | 0.017 | 0.030 | 0.006 | χ² + V de Cramér + Spearman | descartar | Asociación con el fraude por debajo del criterio (p Holm = 0.03, V = 0.017) |
| IEEE-CIS | addr1_faltante | binaria | 0.000 | 0.115 | 9.700e-163 | 0.115 | χ² + V de Cramér | conservar | p Holm = 9.7e-163, V = 0.115 |
| IEEE-CIS | n_previas | numérica | 0.000 | 0.034 | 1.364e-11 | 0.033 | χ² + V de Cramér + Spearman | conservar | p Holm = 1.4e-11, V = 0.034; no es redundante con ninguna conservada |
| IEEE-CIS | z_monto | numérica | 0.098 | 0.029 | 2.260e-07 | 0.026 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.3e-07, V = 0.029; no es redundante con ninguna conservada |
| IEEE-CIS | supera_max_historico | binaria | 0.056 | 0.014 | 0.056 | -0.008 | χ² + V de Cramér | descartar | Asociación con el fraude por debajo del criterio (p Holm = 0.056, V = 0.014) |
| IEEE-CIS | horas_desde_previa | numérica | 0.056 | 0.056 | 2.104e-34 | -0.056 | χ² + V de Cramér + Spearman | conservar | p Holm = 2.1e-34, V = 0.056; no es redundante con ninguna conservada |
| IEEE-CIS | sin_historial | binaria | 0.000 | 0.011 | 0.090 | -0.011 | χ² + V de Cramér | descartar | Asociación con el fraude por debajo del criterio (p Holm = 0.09, V = 0.011) |
| IEEE-CIS | dist2 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | D6 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | D7 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | D12 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | D13 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | D14 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_03 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_04 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_07 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_08 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_18 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_21 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_22 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_23 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_24 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_25 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_26 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| IEEE-CIS | id_27 | — | — | — | — | — | diagnóstico de faltantes | descartar (en limpieza) | Más de 90 % de faltantes |
| ULB | Time | — | — | — | — | — | ninguna (rol fijo) | conservar (tiempo) | Va al DW como dim_fecha |
| ULB | Class | — | — | — | — | — | ninguna (rol fijo) | conservar (etiqueta) | Va al DW como hechos.es_fraude |
| ULB | V1 | numérica | 0.000 | 0.051 | 1.664e-130 | -0.044 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 1.7e-130, V = 0.051; no es redundante con ninguna conservada |
| ULB | V2 | numérica | 0.000 | 0.064 | 1.877e-203 | 0.052 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 1.9e-203, V = 0.064; no es redundante con ninguna conservada |
| ULB | V3 | numérica | 0.000 | 0.068 | 1.050e-231 | -0.060 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 1.1e-231, V = 0.068; no es redundante con ninguna conservada |
| ULB | V4 | numérica | 0.000 | 0.074 | 1.574e-271 | 0.063 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 1.6e-271, V = 0.074; no es redundante con ninguna conservada |
| ULB | V5 | numérica | 0.000 | 0.045 | 8.223e-100 | -0.034 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 8.2e-100, V = 0.045; no es redundante con ninguna conservada |
| ULB | V6 | numérica | 0.000 | 0.044 | 8.371e-97 | -0.038 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 8.4e-97, V = 0.044; no es redundante con ninguna conservada |
| ULB | V7 | numérica | 0.000 | 0.061 | 9.311e-185 | -0.048 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 9.3e-185, V = 0.061; no es redundante con ninguna conservada |
| ULB | V8 | numérica | 0.000 | 0.040 | 2.251e-79 | 0.024 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 2.3e-79, V = 0.040; no es redundante con ninguna conservada |
| ULB | V9 | numérica | 0.000 | 0.057 | 3.693e-158 | -0.049 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 3.7e-158, V = 0.057; no es redundante con ninguna conservada |
| ULB | V10 | numérica | 0.000 | 0.070 | 4.580e-243 | -0.060 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 4.6e-243, V = 0.070; no es redundante con ninguna conservada |
| ULB | V11 | numérica | 0.000 | 0.069 | 9.425e-238 | 0.060 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 9.4e-238, V = 0.069; no es redundante con ninguna conservada |
| ULB | V12 | numérica | 0.000 | 0.072 | 1.515e-258 | -0.064 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 1.5e-258, V = 0.072; no es redundante con ninguna conservada |
| ULB | V13 | numérica | 0.000 | 0.010 | 2.766e-04 | -0.001 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 0.00028, V = 0.010; no es redundante con ninguna conservada |
| ULB | V14 | numérica | 0.000 | 0.076 | 1.226e-286 | -0.065 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 1.2e-286, V = 0.076; no es redundante con ninguna conservada |
| ULB | V15 | numérica | 0.000 | 0.005 | 0.148 | -0.004 | χ² + V de Cramér + Spearman + PCA | descartar | Asociación con el fraude por debajo del criterio (p Holm = 0.15, V = 0.005) |
| ULB | V16 | numérica | 0.000 | 0.064 | 2.620e-206 | -0.051 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 2.6e-206, V = 0.064; no es redundante con ninguna conservada |
| ULB | V17 | numérica | 0.000 | 0.060 | 7.635e-181 | -0.044 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 7.6e-181, V = 0.060; no es redundante con ninguna conservada |
| ULB | V18 | numérica | 0.000 | 0.050 | 4.334e-124 | -0.037 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 4.3e-124, V = 0.050; no es redundante con ninguna conservada |
| ULB | V19 | numérica | 0.000 | 0.037 | 9.522e-67 | 0.024 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 9.5e-67, V = 0.037; no es redundante con ninguna conservada |
| ULB | V20 | numérica | 0.000 | 0.038 | 6.455e-71 | 0.022 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 6.5e-71, V = 0.038; no es redundante con ninguna conservada |
| ULB | V21 | numérica | 0.000 | 0.051 | 4.456e-130 | 0.035 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 4.5e-130, V = 0.051; no es redundante con ninguna conservada |
| ULB | V22 | numérica | 0.000 | 0.007 | 0.081 | 0.004 | χ² + V de Cramér + Spearman + PCA | descartar | Asociación con el fraude por debajo del criterio (p Holm = 0.081, V = 0.007) |
| ULB | V23 | numérica | 0.000 | 0.026 | 6.923e-32 | -0.006 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 6.9e-32, V = 0.026; no es redundante con ninguna conservada |
| ULB | V24 | numérica | 0.000 | 0.011 | 1.479e-04 | -0.008 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 0.00015, V = 0.011; no es redundante con ninguna conservada |
| ULB | V25 | numérica | 0.000 | 0.012 | 9.848e-06 | 0.003 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 9.8e-06, V = 0.012; no es redundante con ninguna conservada |
| ULB | V26 | numérica | 0.000 | 0.007 | 0.081 | 0.005 | χ² + V de Cramér + Spearman + PCA | descartar | Asociación con el fraude por debajo del criterio (p Holm = 0.081, V = 0.007) |
| ULB | V27 | numérica | 0.000 | 0.047 | 4.307e-108 | 0.030 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 4.3e-108, V = 0.047; no es redundante con ninguna conservada |
| ULB | V28 | numérica | 0.000 | 0.041 | 9.825e-84 | 0.019 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 9.8e-84, V = 0.041; no es redundante con ninguna conservada |
| ULB | Amount | numérica | 0.000 | 0.026 | 6.202e-32 | -0.007 | χ² + V de Cramér + Spearman + PCA | conservar | p Holm = 6.2e-32, V = 0.026; no es redundante con ninguna conservada |
| ULB | hora_del_dia | numérica | 0.000 | 0.016 | 8.712e-12 | -0.015 | χ² + V de Cramér + Spearman | conservar | p Holm = 8.7e-12, V = 0.016; no es redundante con ninguna conservada |
| ULB | monto_cero | binaria | 0.000 | 0.022 | 1.469e-24 | 0.022 | χ² + V de Cramér | conservar | p Holm = 1.5e-24, V = 0.022 |
