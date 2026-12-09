"""Entrenamiento (HECHO), carga y prediccion del modelo.

El modelo se guarda como un unico joblib con un diccionario:
    {"modelo": Pipeline, "variables": [...], "version": "1.0.0"}
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from gimnasio.config import RUTA_DATOS, RUTA_MODELO, SEMILLA, VERSION_MODELO
from gimnasio.datos import OBJETIVO, VARIABLES, cargar_datos, codificar, limpiar
from gimnasio.schemas import PrediccionSalida, SocioEntrada

UMBRAL_MEDIO = 0.3
UMBRAL_ALTO = 0.6


def entrenar(ruta=RUTA_DATOS):
    """Lee, limpia y codifica el CSV, entrena el modelo y devuelve (modelo, metricas) (HECHO)."""
    limpio = limpiar(cargar_datos(ruta))
    X = codificar(limpio)
    y = limpio[OBJETIVO].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEMILLA, stratify=y
    )
    modelo = Pipeline([("escalado", StandardScaler()), ("clasificador", LogisticRegression())])
    modelo.fit(X_train, y_train)
    metricas = {"filas": len(limpio), "f1": round(f1_score(y_test, modelo.predict(X_test)), 4)}
    return modelo, metricas


def guardar(modelo, ruta=RUTA_MODELO) -> Path:
    """Guarda el payload en `ruta` creando la carpeta si hace falta (HECHO)."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"modelo": modelo, "variables": VARIABLES, "version": VERSION_MODELO}, ruta)
    return ruta


def main():
    """Entrena y guarda el modelo: uv run python -m gimnasio.modelo (HECHO)."""
    modelo, metricas = entrenar()
    print("Metricas:", metricas)
    print("Modelo guardado en", guardar(modelo))

def cargar_modelo(ruta=RUTA_MODELO) -> dict:
    # TODO C2
    modelo = joblib.load(ruta)
    return modelo


def clasificar_riesgo(probabilidad: float) -> str:
    # TODO C2
    if probabilidad < UMBRAL_MEDIO:
        return "bajo"
    elif probabilidad < UMBRAL_ALTO:
        return "medio"
    else:
        return "alto"


def predecir(entrada: SocioEntrada, payload: dict) -> PrediccionSalida:
    # TODO C2
    #nota: el payload tiene la forma {"modelo": <modelo de sklearn>, "variables": [...], "version": "1.0.0"}
    fila = pd.DataFrame([entrada.model_dump()]) #entrada es un objeto de pydantic q creamos en schemas y para convertilo a dict hay q usar el model_dump
    fila = codificar(fila)

    prob = round(float(payload["modelo"].predict_proba(fila)[0][1]), 4)
    return PrediccionSalida(probabilidad_baja = prob, riesgo = clasificar_riesgo(prob), version_modelo =payload["version"])

if __name__ == "__main__":
    main()
