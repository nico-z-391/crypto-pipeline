import sys
import os
import logging

# para que encuentre todos los modulos del proyecto
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# enrutado de archivo
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)

# configuracion del logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s — %(name)s — %(levelname)s — %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(BASE_DIR, "logs", "pipeline.log")),
        logging.StreamHandler()  # también imprime en terminal
    ]
)

logger = logging.getLogger(__name__)

# importamos los modulos necesarios para el trabajo
from pipeline.extract import extract
from pipeline.transform import transform
from pipeline.features import build_features
from ml.train import train
from ml.predict import predict

# monedas a utilizar
COINS = ["bitcoin", "ethereum", "solana", "binancecoin", "cardano", "ripple"]

# funcion que ejecute el pipeline
# retrain en falso significa que el pipeline va a realizar todo el proceso excepto reentrenar el modelo, usa el .pkl que existe
# si estuviese en true significa que entrena el modelo y lo guarda para ejecutarlo luego
def run_pipeline(retrain: bool = False):
    # titulo del programa principal
    logger.info("="*50)
    logger.info("PIPELINE INICIADO")
    logger.info("="*50)

    # 1.- Extracción
    logger.info("PASO 1: Extracción de datos")
    extract(coins=COINS)

    # 2. Transformación
    logger.info("PASO 2: Transformación")
    transform(coins=COINS)

    # 3. Features
    logger.info("PASO 3: Construcción de features")
    build_features()

    # 4. Entrenamiento (opcional, no siempre se reentrena)
    if retrain:
        logger.info("PASO 4: Entrenamiento del modelo")
        train()
    else:
        logger.info("PASO 4: Entrenamiento omitido (usar retrain=True para reentrenar)")

    # 5. Predicción
    logger.info("PASO 5: Predicción")
    predict(coins=COINS)

    # final del pipeline
    logger.info("="*50)
    logger.info("PIPELINE FINALIZADO")
    logger.info("="*50)

# funcion para ejecutar el pipeline
if __name__ == "__main__":
    # retrain=True para reentrenar el modelo, False para solo predecir
    run_pipeline(retrain=False)