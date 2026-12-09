"""Rutas y constantes del modelo (HECHO)."""
import os
from pathlib import Path

# gimnasio/config.py -> parents[1] es la carpeta backend/
RAIZ = Path(__file__).resolve().parents[1]
RUTA_DATOS = RAIZ / "data" / "socios_gimnasio.csv"
RUTA_MODELO = Path(os.environ.get("MODEL_PATH", RAIZ / "models" / "modelo_bajas.joblib"))
VERSION_MODELO = "1.0.0"
SEMILLA = 42
