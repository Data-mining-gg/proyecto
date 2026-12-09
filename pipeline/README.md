# Pipeline E2 · de staging al DW poblado

Un solo punto de entrada (`run_pipeline.py`) con pasos separados y nombrados:

| # | Paso | Módulo | Qué hace |
|---|---|---|---|
| 1 | `ingesta` | `src/ingesta.py` | Lee staging (y lo vuelve a cargar si el sandbox lo borró) y arma el dataset analítico al grano de E1 |
| 2 | `eda` | `src/eda.py` | Descriptiva, Gini, entropía y figuras sobre los datos sin limpiar |
| 3 | `calidad` | `src/calidad.py` | Diagnóstico: faltantes, duplicados, atípicos, inconsistencias, rangos y llaves |
| 4 | `limpieza` | `src/limpieza.py` | Aplica los tratamientos y escribe el registro de limpieza |
| 5 | `reduccion` | `src/reduccion.py` | Chi-cuadrada + V de Cramér, Spearman y PCA; tabla de decisión por variable |
| 6 | `muestreo` | `src/muestreo.py` | Verifica que la muestra de staging represente a la población |
| 7 | `verificacion` | `src/verificacion.py` | Compara las medidas clave antes y después de preparar |
| 8 | `carga` | `src/carga.py` | Crea el esquema estrella (CREATE OR REPLACE), lo puebla, valida y ejecuta las vistas del mart |

Los parámetros (semilla, umbrales, nombres de datasets, rutas) están en `config.yaml`. El SQL está
en `../sql/` (versión 2 del de E1), en dialecto BigQuery; en local se traduce a DuckDB con
`sqlglot`. Todas las rutas son relativas a esta carpeta.

## Instalación

Python 3.13.

```bash
cd pipeline
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución rápida, sin credenciales (prueba desde un clon limpio)

Usa la muestra chica que sí está en el repo (`data/sample/`) y un DW local en DuckDB:

```bash
python run_pipeline.py --backend local --perfil muestra
```

Tarda alrededor de 1 minuto. Las tablas y figuras quedan en `salidas/muestra/` (no se suben al repo)
y no sobrescribe lo que publica el sitio.

## Ejecución completa

### 1. Datos de staging

Las muestras de staging (635,146 filas de PaySim, 70,537 de IEEE-CIS y 284,807 de ULB) pesan
demasiado para el repo. Se regeneran con el script de muestreo de E1 a partir de los archivos de
Kaggle, que se descargan a mano por sus condiciones de uso. El script elige 1 de cada 10 cuentas con
crc32, así que siempre salen exactamente las mismas filas que hay en `fraude_staging`:

```bash
# en data/raw/: paysim.csv, train_transaction.csv, train_identity.csv, creditcard.csv
python ../entregas/E1_arquitectura_dw/scripts/muestreo.py \
    --paysim data/raw/paysim.csv --ieee-dir data/raw --salida data/staging
cp data/raw/creditcard.csv data/staging/ulb_creditcard.csv
```

Con BigQuery, si las tablas de `fraude_staging` ya existen el pipeline las lee tal cual. Si no
existen (el sandbox borra las tablas a los 60 días), el paso `ingesta` las vuelve a cargar desde
`data/staging/` sin cambiar ningún valor; ULB se copia otra vez del dataset público.

### 2. Autenticación (solo backend BigQuery)

Credenciales de aplicación por defecto; nunca se sube una llave al repo:

```bash
gcloud auth application-default login
gcloud config set project <id-del-proyecto>     # o export GOOGLE_CLOUD_PROJECT=<id>
```

### 3. Correr

```bash
python run_pipeline.py --backend local    --perfil completo   # DW en DuckDB, ~5 min
python run_pipeline.py --backend bigquery --perfil completo   # DW en BigQuery, ~10 min
```

Con el perfil `completo` las tablas y figuras se escriben en
`../entregas/E2_eda_preparacion/resultados/` e `img/`, que es lo que muestra el sitio. El paso más
lento en local es la correlación de Spearman de IEEE-CIS (unos 2 minutos); en BigQuery, la subida de
`dim_cuenta` y `hechos_transaccion` (~1 millón de filas cada una).

En local DuckDB usa como máximo 4 hilos y 4 GB (`local.hilos` y `local.memoria` en `config.yaml`).

## Correr solo algunos pasos

Cada paso guarda su resultado en `salidas/<perfil>/`, así que se puede retomar:

```bash
python run_pipeline.py --pasos limpieza reduccion
```

## Qué garantiza

- **Idempotente:** las tablas del DW se recrean con `CREATE OR REPLACE` antes de cargar; staging no
  se toca.
- **Semilla fija** (`semilla` en `config.yaml`) y versiones fijadas en `requirements.txt`.
- **Sin fuga:** todo lo que aprende de los datos (categorías raras, cortes de cuantiles, mediana,
  estandarización, PCA, selección por chi-cuadrada) se ajusta solo con el 80 % más antiguo de las
  transacciones de cada fuente (partición `entrenamiento`).
- **Validaciones automáticas** (`../sql/validaciones.sql` y asserts en el código): grano único, llaves
  no nulas, sin huérfanas, versiones SCD2 vigentes, rangos válidos, y un control cruzado entre la
  vista de P1 en SQL y el perfil calculado en pandas. Si alguna falla, el pipeline se detiene.
- **Registro por paso:** `registro_pasos.md` con filas de entrada y salida, y el registro de
  limpieza.

## Regenerar la muestra del repo

Solo hace falta si cambian las muestras de staging:

```bash
python -c "from src.comun import *; from src.muestreo import generar_muestra_repo; \
generar_muestra_repo(Contexto(cargar_config(RAIZ / 'config.yaml'), 'completo', 'local'))"
```
