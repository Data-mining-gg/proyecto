| familia | hiperparametros | recall_monto | pr_auc | segundos |
|---|---|---|---|---|
| línea base trivial | — | 0.000 | 8.649e-04 | 0.330 |
| línea base: regla actual | — | 0.001 | 0.004 | 0.204 |
| línea base: regla de monto | — | 0.568 | 0.055 | 0.280 |
| regresión logística | C=0.01 | 0.294 | 0.029 | 4.537 |
| regresión logística | C=0.1 | 0.276 | 0.030 | 3.077 |
| regresión logística | C=1.0 | 0.276 | 0.030 | 3.264 |
| árbol CART | max_depth=4, min_samples_leaf=50 | 0.283 | 0.147 | 2.578 |
| árbol CART | max_depth=4, min_samples_leaf=200 | 0.154 | 0.050 | 2.633 |
| árbol CART | max_depth=6, min_samples_leaf=50 | 0.633 | 0.208 | 3.274 |
| árbol CART | max_depth=6, min_samples_leaf=200 | 0.731 | 0.097 | 3.186 |
| árbol CART | max_depth=8, min_samples_leaf=50 | 0.769 | 0.221 | 3.487 |
| árbol CART | max_depth=8, min_samples_leaf=200 | 0.734 | 0.098 | 3.502 |
| gradient boosting | learning_rate=0.05, max_leaf_nodes=15 | 0.855 | 0.266 | 12.530 |
| gradient boosting | learning_rate=0.05, max_leaf_nodes=31 | 0.849 | 0.254 | 16.508 |
| gradient boosting | learning_rate=0.1, max_leaf_nodes=15 | 0.713 | 0.246 | 12.937 |
| gradient boosting | learning_rate=0.1, max_leaf_nodes=31 | 0.704 | 0.206 | 16.038 |
