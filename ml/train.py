import os
import pandas as pd
import joblib
import logging
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from lightgbm import LGBMClassifier

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATURES_DIR = os.path.join(BASE_DIR, "data", "features")
MODEL_DIR = os.path.join(BASE_DIR, "ml")

# columnas a tener en cuenta para los modelos
FEATURES = [
    "price_change_pct",
    "rolling_mean_7",
    "rolling_mean_30",
    "volatility_7",
    "volume_change_pct",
    "day_of_week",
    "month"
]
# columna a tener en cuenta para prediccion
TARGET = "target"

# funcion de entrenamiento
def train():
    logger.info("Entrenamiento iniciado")

    # cargar el archivo con features
    input_path = os.path.join(FEATURES_DIR, "crypto_features.parquet")
    df = pd.read_parquet(input_path)

    # separamos en variables de entrenamiento y prueba
    X = df[FEATURES]
    y = df[TARGET]

    # split train/test
    # shuffle dice que el conjuto de datos no se mezcle antes de dividirlo
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, shuffle=False)

    # se usaran 4 modelos para ver cual es mejor
    # modelos a comparar
    modelos = {
        "DecisionTree": DecisionTreeClassifier(random_state=42),
        "RandomForest": RandomForestClassifier(n_estimators=100, random_state=42),
        "GradientBoosting": GradientBoostingClassifier(n_estimators=100, random_state=42),
        "LightGBM": LGBMClassifier(n_estimators=100, random_state=42, verbose=-1)
    }

    mejor_modelo = None
    mejor_Accuracy = 0
    mejor_nombre = ""

    # bucles de los modelos
    for nombre, modelo in modelos.items():
        # entrenamos los modelos
        modelo.fit(X_train, y_train)
        # prediccion
        y_pred = modelo.predict(X_test)
        # acertividad de los modelos
        accuracy = accuracy_score(y_test, y_pred)

        # impresion de la informacion por modelos
        logger.info(f"{nombre} — accuracy: {accuracy:.4f}")
        print(f"\n{'='*40}")
        print(f"Modelo: {nombre}")
        print(f"Accuracy: {accuracy:.4f}")
        print(classification_report(y_test, y_pred))

        # si el rendimiento del modelo actual es mejor que el anterior se ejecuta lo siguiente
        if accuracy > mejor_Accuracy:
            mejor_Accuracy = accuracy
            mejor_modelo = modelo
            mejor_nombre = nombre
        
        # guardar mejor modelo
        output_path = os.path.join(MODEL_DIR, "model.pkl")
        joblib.dump(mejor_modelo, output_path)
        logger.info(f"Mejor modelo: {mejor_nombre} ({mejor_Accuracy:.4f}) guardado en {output_path}")
        print(f"\nMejor modelo: {mejor_nombre} con accuracy {mejor_Accuracy:.4f}")

# funcion para ejecutar la funcion
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    train()

# el mejor modelo: LightGBM con accuracy 0.5878