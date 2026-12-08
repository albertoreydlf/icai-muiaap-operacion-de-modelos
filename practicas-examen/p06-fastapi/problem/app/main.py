"""Punto de entrada de la API (TU).

Arranque, desde la raiz del proyecto:  uv run uvicorn app.main:app --reload
Documentacion interactiva:            http://localhost:8000/docs
"""
from fastapi import FastAPI

from app.routers import health, predict

app = FastAPI(
    title="API de riesgo de cancelacion",
    description="Predice el riesgo de que se cancele una reserva de hotel (datos sinteticos).",
    version="0.6.0",
)

# TODO 1: registra en `app` los routers de health y predict (investiga
#   app.include_router). Sin esto las rutas existen en su fichero pero la API
#   no las expone: responderian 404.
#   Comprobacion: tests/test_api.py::test_health (junto con el TODO 2)
app.include_router(health.router) # enchufo las rutas de health.py a la app
app.include_router(predict.router) # enchufo las rutas de predict.py a la app

#Sintaxis:
#app.include_router(...) → función de la app que le añade un router con todas sus rutas.
#health.router → fichero.variable: la variable router que está dentro del fichero health.

#Cómo está montada una API con FastAPI
#La app (app = FastAPI(...) en main.py) es la API entera. Es lo que arranca el servidor.
#Una ruta es una dirección más un método. Por ejemplo GET /health o POST /predict. Cada ruta es una función de Python: cuando llega una petición a esa dirección, FastAPI ejecuta esa función y devuelve lo que ella devuelva, convertido a JSON.
#Un router (APIRouter) es un grupo de rutas guardado en su propio fichero, para no meterlo todo en main.py. Aquí hay dos: routers/health.py y routers/predict.py.
#Los routers hay que "enchufarlos" a la app. Si no, las rutas existen en su fichero pero la API no las conoce, y responde 404 (no encontrado)