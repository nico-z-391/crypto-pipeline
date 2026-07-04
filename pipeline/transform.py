# aqui tomaremos los datos .json y los limpiarmeos para tener un archivo parquet limpio
# columnas que tendra el archivo: timestamp | date | coin | price | market_cap | total_volume

import os
import json
import pandas as pd
from datetime import datetime
import logging

# logger para poder registrar distintos mensajes del sistema
logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
# se guardara en data/processed
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

# tomando la informacion del json y transformandola en un dataframe
def parse_coin_json(filepath: str, coin: str) -> pd.DataFrame:
    with open(filepath, "r") as f:
        data = json.load(f)

    prices = data["prices"]
    market_caps = data["market_caps"]
    total_volumes = data["total_volumes"]

    df = pd.DataFrame({
        "timestamp": [pd.to_datetime(p[0], unit="ms") for p in prices],
        "date": [pd.to_datetime(p[0], unit="ms").date() for p in prices],
        "coin": coin,
        "price": [p[1] for p in prices],
        "market_cap": [m[1] for m in market_caps],
        "total_volume": [v[1] for v in total_volumes],
    })

    return df

# reccoe una lista de monedas y procesa los archivos JSON correspondientes, eliminando duplicados, idempotencia, etc
def transform(coins: list = ["bitcoin", "ethereum", "binancecoin", "solana", "ripple", "cardano"]):
    logger.info("Transformación iniciada")
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    # array vacio donde se guardara la informacion de los registros
    all_dfs = []

    # en este ciclo, para cada criptomoneda se buscan todos los archivos JSON en el directorio `RAW_DIR` que comiencen con el nombre de la moneda y terminen en `.json`.
    for coin in coins:
        # Buscar todos los JSON de esta moneda
        files = sorted([
            f for f in os.listdir(RAW_DIR)
            if f.startswith(coin) and f.endswith(".json") and "checkpoint" not in f
        ])

        # si no encuentra archivos para cada moneda lanza un mensaje y continua el roceso con la siguiente modeda
        if not files:
            logger.warning(f"{coin}: no se encontraron archivos raw")
            continue
        # se carga cada uno, se procesa con `parse_coin_json` y se almacena en una lista de DataFrames
        coin_dfs = []
        for filename in files:
            filepath = os.path.join(RAW_DIR, filename)
            df = parse_coin_json(filepath, coin)
            coin_dfs.append(df)

        # Combinar y eliminar duplicados por timestamp
        # lo de eiminar duplicados seria idempotencia asi no se sobreescribe nada
        # Se combinan todos los DataFrames para una criptomoneda y se eliminan duplicados. Luego, los datos se ordenan por timestamp y se resetea el índice.
        coin_df = pd.concat(coin_dfs).drop_duplicates(subset=["timestamp", "coin"])
        coin_df = coin_df.sort_values("timestamp").reset_index(drop=True)

        # Se almacena cada DataFrame en una lista y se registra la cantidad de registros procesados
        all_dfs.append(coin_df)
        logger.info(f"{coin}: {len(coin_df)} registros procesados")

    # Si no hay DataFrames procesados, se registra un error y se termina la funcion
    if not all_dfs:
        logger.error("No hay datos para procesar")
        return

    # Si hay datos procesados, se combinan todos los DataFrames y se guarda el resultado final en un archivo parquet.
    final_df = pd.concat(all_dfs).reset_index(drop=True)

    output_path = os.path.join(PROCESSED_DIR, "crypto_processed.parquet")
    final_df.to_parquet(output_path, index=False)
    logger.info(f"Parquet guardado en {output_path}")

# # el archivo ejecuta las funciones
if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    transform()