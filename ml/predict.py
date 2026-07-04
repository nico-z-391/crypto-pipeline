import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
import joblib
import logging
from datetime import datetime
from db.database import guardar_predicciones

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATURES_DIR = os.path.join(BASE_DIR, "data", "features")
MODEL_DIR = os.path.join(BASE_DIR, "ml")

# features del modelo
FEATURES = [
    "price_change_pct",
    "rolling_mean_7",
    "rolling_mean_30",
    "volatility_7",
    "volume_change_pct",
    "day_of_week",
    "month"
]

# funcion para predecir: Si la modeda seleccionada tendera al alza o baja de su valor
def predict(coins: list = ['bitcoin']):
    logger.info("Prediccion iniciada")

    # cargar el archivo modelo
    model_path = os.path.join(MODEL_DIR, "model.pkl")
    modelo = joblib.load(model_path)

    # cargar el archivo de features(características)
    input_path = os.path.join(FEATURES_DIR, "crypto_features.parquet")
    df = pd.read_parquet(input_path)

    # lista donde se gusrdara los resultados
    resultados = []

    for coin in coins:
        # ordenamos la moneda por fecha
        df_coin = df[df["coin"] == coin].sort_values("timestamp")
        print(f"{coin}: {len(df_coin)} registros encontrados")
        # si esta vacio el logger lanzara un mensaje de error
        if df_coin.empty:
            logger.warning(f"{coin}: no se encontraron datos")
            continue

        # tomar el ultimo registro de la moneda, el mas reciente
        ultimo = df_coin.iloc[[-1]] # tomamos el ultimo del array
        X = ultimo[FEATURES]
        #print(f'x: {X}')

        # realizamos la prediccion en base al ultimo elemento
        prediccion = modelo.predict(X)[0]
        #print(f'prediccion: {prediccion}')
        probabilidad = modelo.predict_proba(X)[0]

        # ingresamos dentro del array el resultado con cierto formato
        resultado = {
            "coin": coin,
            "fecha_prediccion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "ultimo_precio": float(round(ultimo["price"].values[0], 2)),
            "prediccion": "SUBE 📈" if prediccion == 1 else "BAJA 📉",
            "probabilidad_sube": float(round(probabilidad[1] * 100, 2)),
            "probabilidad_baja": float(round(probabilidad[0] * 100, 2)),
        }

        # introducimos dentro del array resultados lo que estaba en el diccionario de resultado
        resultados.append(resultado)

        # imprimiendo los resultados
        print(f"\n{'='*40}")
        print(f"Moneda:          {coin.upper()}")
        print(f"Último precio:   ${resultado['ultimo_precio']:,}")
        print(f"Predicción:      {resultado['prediccion']}")
        print(f"Prob. sube:      {resultado['probabilidad_sube']}%")
        print(f"Prob. baja:      {resultado['probabilidad_baja']}%")
        print(f"Fecha:           {resultado['fecha_prediccion']}")

        # guardamos esto en la db
        guardar_predicciones(resultados)
    
    return resultados

# funcion que ejecuta la funcion principal
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # cambiar la lista para elegir las monedas que se quieran predecir
    # monedas: bitcoin - ethereum - solana - binancecoin - cardano - ripple
    coins_A_predecir = ['bitcoin', 'ethereum', 'solana', 'binancecoin', 'cardano', 'ripple']
    predict(coins_A_predecir)