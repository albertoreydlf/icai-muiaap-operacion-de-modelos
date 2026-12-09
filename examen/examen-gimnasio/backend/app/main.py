"""Punto de entrada de la API (HECHO).

En local:       uv run uvicorn app.main:app --reload
En contenedor:  uvicorn app.main:app --host 0.0.0.0 --port 8000
"""
from fastapi import FastAPI

from app.routers import health, predict

app = FastAPI(
    title="API de riesgo de baja de socios",
    description="Predice si un socio del gimnasio se dara de baja (datos sinteticos).",
    version="1.0.0",
)

app.include_router(health.router)
app.include_router(predict.router)
