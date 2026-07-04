import psycopg2
import logging
import os
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

# se conecta a la db que posea las configuraciones antes colocadas
def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def guardar_predicciones(resultados: list):
    conn = get_connection()
    cursor = conn.cursor()

    for r in resultados:
        cursor.execute("""
            INSERT INTO predictions (coin, predicted_at, ultimo_precio, prediccion, probabilidad_sube, probabilidad_baja)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            r["coin"],
            r["fecha_prediccion"],
            r["ultimo_precio"],
            r["prediccion"],
            r["probabilidad_sube"],
            r["probabilidad_baja"]
        ))

    conn.commit()
    cursor.close()
    conn.close()
    logger.info(f"{len(resultados)} predicciones guardadas en DB")