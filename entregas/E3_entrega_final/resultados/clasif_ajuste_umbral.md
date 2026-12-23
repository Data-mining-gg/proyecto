| metodo | elegido | umbral_alta | umbral_media | recall_monto_alta | recall_monto_alta_o_media | fpr_alta | volumen_media | volumen_alta | fraudes_alta | fraudes_media | fraudes_total | pr_auc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preliminar: umbral de todos los folds de validación, modelo reentrenado con todo entrenamiento | no | 0.932 | 0.387 | 0.953 | 0.984 | 0.009 | 0.045 | 0.012 | 312 | 55 | 432 | 0.490 |
| ajustado: umbral del bloque de validación más reciente, con el mismo modelo que se usa | sí | 0.949 | 0.468 | 0.914 | 0.980 | 0.005 | 0.038 | 0.007 | 261 | 99 | 432 | 0.496 |
