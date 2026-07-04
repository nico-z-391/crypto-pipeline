# En este archvo se hara la extraccion de los datos pertenecientes a la api
# se guardaran de forma cruda para luego su transformacion, carga, etc.

import requests
import json
import os
from datetime import datetime
import logging
import time

# Incrementalidad — si ya existe un checkpoint, solo pide 30 días en vez de 365. Primera corrida trae el historial completo, las siguientes solo lo nuevo.
# Idempotencia — cada archivo raw tiene timestamp en el nombre, nunca sobreescribe nada.
# Logging — usa el logger en vez de prints, así todo queda en pipeline.log.
# Manejo de errores — si la API falla, loggea el error y retorna None sin explotar todo el pipeline.

# registra los acontecimientos de cada objeto de la app
# con el name hace que se obtenga el nombre de cada objeto que activo un mensaje en la app
logger = logging.getLogger(__name__)

BASE_URL = "https://api.coingecko.com/api/v3"
# ruta donde se almacenaran los objetos originales sin procesar
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

# funcion de timestmap para checkpoint (Incrementalidad) para autoguardado
def get_last_timestamp(coin: str) -> int:
    # Retorna el último timestamp guardado para incrementalidad
    checkpoint_path = f"{RAW_DIR}/{coin}_checkpoint.json"
    if os.path.exists(checkpoint_path):
        with open(checkpoint_path, 'r') as f:
            data = json.load(f)
            return data.get('last_timestamp')
    return None

# funcion para guardar el checkpoint
def save_checkpoint(coin: str, timestamp: int):
    # Guarda el último timestmap procesado
    checkpoint_path = f"{RAW_DIR}/{coin}_checkpoint.json"
    with open(checkpoint_path, "w") as f:
        json.dump({"last_timestamp": timestamp}, f)

# llamada a la api(CoinGecko) y guardamos la respuesta cruda en carpeta raw
def fetch_coin_history(coin: str, days: int = 365):
    # Llama a CoinGecko y guarda respuesta cruda en raw/
    url = f"{BASE_URL}/coins/{coin}/market_chart"
    # parametros a obtener
    params = {
        "vs_currency": "usd",
        "days": days,
        "interval": "daily"
    }

    # llamada
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        # Guardar JSON crudo con timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"{RAW_DIR}/{coin}_{timestamp}.json"

        os.makedirs(RAW_DIR, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(data, f) # tomamos el diccionario y lo guardamos en formato json
        
        # Guardar checkpoint con el último timestamp de los datos
        last_ts = data["prices"][-1][0]
        save_checkpoint(coin, last_ts)
        
        logger.info(f"{coin}: datos guardados en {output_path}")
        return output_path
    except requests.exceptions.RequestException as e:
        logger.error(f"{coin}: error al llamar a la API — {e}")
        return None

# funcion que extrea las monedas de la api
def extract(coins: list = ["bitcoin", "ethereum", "binancecoin", "solana", "ripple", "cardano"]):
    logger.info("Iniciando extracción...")
    for coin in coins:
        last_ts = get_last_timestamp(coin)
        # Si ya tenemos datos, solo pedimos los últimos 30 días
        days = 365 if last_ts is None else 30
        fetch_coin_history(coin, days=days)
        time.sleep(5) # espera cinco segundos entre cada llamada
    logger.info("Extracción finalizada.")

# el archivo ejecuta las funciones
if __name__ == "__main__":
    extract()