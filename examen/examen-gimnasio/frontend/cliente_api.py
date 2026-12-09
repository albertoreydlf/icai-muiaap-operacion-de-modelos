"""Cliente HTTP del frontend (HECHO, no tocar).

Configuracion por variables de entorno (en Docker las pone compose.yaml):
    API_URL   URL de la API. Dentro de la red de compose: http://backend:8000
    API_KEY   clave que se envia en la cabecera X-API-Key
"""
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", "")
TIMEOUT_SEGUNDOS = 10.0

ETIQUETAS = {
    "edad": "Edad",
    "meses_antiguedad": "Meses de antigüedad",
    "visitas_mes": "Visitas en el último mes",
    "plan": "Plan",
    "cuota_mensual": "Cuota mensual (€)",
    "entrenador_personal": "Entrenador personal",
    "quejas_ultimo_anio": "Quejas en el último año",
}


def traducir_errores(detalle: list[dict]) -> list[str]:
    """`detail` de un 422 de FastAPI -> frases con la etiqueta del formulario."""
    mensajes = []
    for error in detalle:
        loc = error.get("loc", [])
        etiqueta = ETIQUETAS.get(loc[1] if len(loc) > 1 else None, "Socio")
        mensajes.append(f"{etiqueta}: {error.get('msg', '').removeprefix('Value error, ')}")
    return mensajes


def consultar(valores: dict) -> dict:
    """Devuelve {"ok": True, "prediccion": {...}} o {"ok": False, "errores": [...]}."""
    try:
        respuesta = httpx.post(
            f"{API_URL}/predict",
            json=valores,
            headers={"X-API-Key": API_KEY},
            timeout=TIMEOUT_SEGUNDOS,
        )
    except httpx.RequestError:
        return {"ok": False, "errores": [f"No se puede conectar con la API en {API_URL}."]}

    if respuesta.status_code == 200:
        return {"ok": True, "prediccion": respuesta.json()}
    if respuesta.status_code == 422:
        return {"ok": False, "errores": traducir_errores(respuesta.json()["detail"])}
    if respuesta.status_code == 401:
        return {"ok": False, "errores": ["La API rechaza la clave del frontend (revisar API_KEY)."]}
    if respuesta.status_code == 503:
        return {"ok": False, "errores": ["El modelo no está disponible en la API."]}
    return {"ok": False, "errores": [f"Error inesperado de la API ({respuesta.status_code})."]}
