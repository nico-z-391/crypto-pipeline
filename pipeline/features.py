# aqui se gestionaran las fearutes del proyecto ML
# se busca predecir con el modelo si el precio de las monedas sube o baja en las proximas 24 horas

import os
import pandas as pd
import logging

logger = logging.Logger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
FEATURES_DIR = os.path.join(BASE_DIR, "data", "features")

# funcion que obtiene archivo y transforma los datos creando nuevas columnas y separando en nuevo archivo en otro directorio
def build_features():
    logger.info('Construccion de features iniciada')
    os.makedirs(FEATURES_DIR, exist_ok=True)

    input_path = os.path.join(PROCESSED_DIR, "crypto_processed.parquet")
    df = pd.read_parquet(input_path)

    df = df.sort_values(["coin", "timestamp"]).reset_index(drop=True)

    # features de precio
    # price_change_pct — % de cambio respecto al punto anterior
    # el metoddo pct_change sirve para calcular el cambio relativo o la variación porcentual entre un elemento actual y un elemento previo
    df["price_change_pct"] = df.groupby("coin")["price"].pct_change() * 100
    # rolling_mean_7 — media móvil de 7 períodos
    # el metodo rolling agrupa un numero especifico de datos consecutivos para aplicarles alguna operacion matematica
    df["rolling_mean_7"] = df.groupby("coin")["price"].transform(lambda x: x.rolling(7).mean())
    # rolling_mean_30 — media móvil de 30 períodos
    df["rolling_mean_30"] = df.groupby("coin")["price"].transform(lambda x: x.rolling(30).mean())
    # volatility_7 — desviación estándar de 7 períodos
    df["volatility_7"] = df.groupby("coin")["price"].transform(lambda x: x.rolling(7).std())

    # fetures de volumen
    # volume_change_pct — % de cambio del volumen respecto al anterior
    df["volume_change_pct"] = df.groupby("coin")["total_volume"].pct_change() * 100

    # features temporales
    # day_of_week — día de la semana (los lunes suelen tener patrones distintos)
    df["day_of_week"] = pd.to_datetime(df["timestamp"]).dt.dayofweek
    # month — mes del año
    df["month"] = pd.to_datetime(df["timestamp"]).dt.month

    # TARGET DEL MODELO
    # target — 1 si el precio subió en el siguiente período, 0 si bajó
    # desplazar los valores de un DataFrame o Serie hacia adelante o hacia atrás un número específico de filas o periodos
    # 1 hacia adelante (la primera fila se rellena con NaN), -1 hacia atras (la ultima fila se rellena con NaN)
    df["target"] = (df.groupby("coin")["price"].shift(-1) > df["price"]).astype(int)

    # Eliminar filas con NaN (primeras filas de rolling y última fila sin target)
    df = df.dropna().reset_index(drop=True)

    # convertimos en parquet y vemos cantidad y directorio donde se guardan los archivos
    output_path = os.path.join(FEATURES_DIR, "crypto_features.parquet")
    df.to_parquet(output_path, index=False)
    logger.info(f"Features guardadas en {output_path} — {len(df)} registros")

# funcion de ejecutar el documento con sus funciones
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    build_features()