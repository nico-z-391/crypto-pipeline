# 🪙 Crypto Pipeline — Data Engineering + Machine Learning

Pipeline completo de extracción, transformación y predicción de precios de criptomonedas, combinando prácticas de **Data Engineering** y **Machine Learning**.

---

## 📌 Descripción

Este proyecto implementa una arquitectura medallion (raw → processed → features) para obtener datos de la API pública de CoinGecko, transformarlos, construir features, entrenar un modelo de clasificación y predecir si el precio de una criptomoneda **subirá o bajará** en el siguiente período. Las predicciones se almacenan en una base de datos PostgreSQL.

---

## 🏗️ Arquitectura

```
crypto-pipeline/
│
├── data/
│   ├── raw/          # Respuestas crudas de la API (JSON)
│   ├── processed/    # Datos limpios y normalizados (Parquet)
│   └── features/     # Variables listas para el modelo (Parquet)
│
├── pipeline/
│   ├── extract.py    # Extracción de datos desde CoinGecko
│   ├── transform.py  # Limpieza y normalización
│   └── features.py   # Construcción de features y target
│
├── ml/
│   ├── train.py      # Entrenamiento y evaluación de modelos
│   ├── predict.py    # Predicción con modelo guardado
│   └── model.pkl     # Mejor modelo entrenado
│
├── db/
│   ├── predictions.sql  # Schema de la tabla en PostgreSQL
│   └── database.py      # Conexión y escritura en DB
│
├── logs/
│   └── pipeline.log  # Registro de cada corrida
│
├── notebooks/
│   ├── eda.ipynb     # Exploración de datos (amplio desarrollo próximamente)
│   └── plots/        # Gráficos del EDA (próximamente)
│
├── .env              # Credenciales (no se sube a GitHub)
├── main.py           # Orquestador principal del pipeline
└── requirements.txt  # Dependencias del proyecto
```

---

## ⚙️ Tecnologías

- **Python 3.12**
- **pandas** — manipulación de datos
- **pyarrow** — lectura/escritura de archivos Parquet
- **requests** — consumo de API REST
- **scikit-learn** — modelos de ML (Decision Tree, Random Forest, Gradient Boosting)
- **LightGBM** — modelo de boosting
- **psycopg2** — conexión a PostgreSQL
- **python-dotenv** — manejo de variables de entorno
- **joblib** — serialización del modelo

---

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/nico-z-391/crypto-pipeline.git
cd crypto-pipeline
```

### 2. Instalar dependencias

```
instalar dependencias nombradas anteriormente
```

### 3. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
DB_HOST=localhost
DB_PORT=tu_puerto
DB_NAME=crypto_pipeline
DB_USER=tu_usuario
DB_PASSWORD=tu_password
```

### 4. Crear la base de datos

En tu servidor PostgreSQL, crea la base de datos `crypto_pipeline` y ejecuta el script:

```sql
CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    coin VARCHAR(20) NOT NULL,
    predicted_at TIMESTAMP NOT NULL,
    ultimo_precio FLOAT NOT NULL,
    prediccion VARCHAR(10) NOT NULL,
    probabilidad_sube FLOAT NOT NULL,
    probabilidad_baja FLOAT NOT NULL,
    actual_result VARCHAR(10) DEFAULT NULL
);
```

---

## 📋 Orden de ejecución (primera vez)

```
1. extract.py       → extrae datos de la API y los guarda en data/raw/
2. transform.py     → limpia los datos y genera data/processed/
3. features.py      → construye features y genera data/features/
4. train.py         → entrena los modelos y guarda el mejor en model.pkl
5. Crear DB         → crear base de datos y tabla en PostgreSQL
6. .env             → configurar credenciales
7. database.py      → verificar conexión
8. main.py          → correr el pipeline completo
```

---

## ▶️ Uso

### Correr el pipeline completo (sin reentrenar)

```bash
python main.py
```

### Correr el pipeline reentrenando el modelo

```python
# En main.py, cambiar:
run_pipeline(retrain=True)
```

### Predecir monedas específicas

```python
# En ml/predict.py, cambiar:
coins_A_predecir = ["bitcoin", "ethereum", "solana"]
```

---

## 🔄 Flujo del pipeline

```
API CoinGecko
     ↓
extract.py → data/raw/        (JSON crudo por moneda y timestamp)
     ↓
transform.py → data/processed/ (Parquet limpio, deduplicado)
     ↓
features.py → data/features/   (Parquet con features + target)
     ↓
train.py → model.pkl           (mejor modelo entre 4 candidatos)
     ↓
predict.py → PostgreSQL        (predicciones con probabilidades)
```

---

## 📊 Features del modelo

| Feature | Descripción |
|---|---|
| `price_change_pct` | % de cambio de precio respecto al período anterior |
| `rolling_mean_7` | Media móvil de 7 períodos |
| `rolling_mean_30` | Media móvil de 30 períodos |
| `volatility_7` | Desviación estándar de 7 períodos |
| `volume_change_pct` | % de cambio del volumen respecto al período anterior |
| `day_of_week` | Día de la semana (0=lunes, 6=domingo) |
| `month` | Mes del año |

**Target:** `1` si el precio sube en el siguiente período, `0` si baja.

---

## 🤖 Modelos evaluados

| Modelo | Resultado |
|---|---|
| Decision Tree | Baseline |
| Random Forest | Competitivo |
| Gradient Boosting | Competitivo |
| **LightGBM** | **Mejor (~58%)** |

> Un accuracy de ~58% sobre datos de mercado cripto es razonable — el modelo supera en 8 puntos porcentuales la predicción aleatoria (50%).

---

## 🪙 Monedas soportadas

- Bitcoin (BTC)
- Ethereum (ETH)
- Solana (SOL)
- BNB (Binance Coin)
- Cardano (ADA)
- XRP (Ripple)

---

## 🚧 En desarrollo

- EDA completo en `notebooks/eda.ipynb`
- Orquestación automática con cron
- Soporte para más monedas
- Evaluación de predicciones pasadas con `actual_result`

---

## 📝 Notas

- `data/` y `logs/` están en `.gitignore` — los datos no se suben al repositorio.
- `.env` nunca debe subirse a GitHub.
- El modelo se reentrena solo cuando se pasa `retrain=True` — no en cada corrida.
- La columna `actual_result` en la tabla `predictions` se puede rellenar a posteriori para evaluar la precisión del modelo en producción.

---

## 👤 Autor

Nicolas Zuñiga 
[GitHub](https://github.com/nico-z-391)