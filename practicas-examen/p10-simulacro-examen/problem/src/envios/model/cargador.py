"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version"} (B3)."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from envios.config import RUTA_MODELO
from envios.data.features import VARIABLES

CLAVES_PAYLOAD = {"modelo", "variables", "version"}


class ModeloIncompatible(ValueError):
    """El fichero existe pero no corresponde con el codigo actual (HECHO)."""


@dataclass(frozen=True)
class ModeloCargado:
    """Modelo listo para predecir (HECHO)."""

    modelo: Any
    version: str


@lru_cache
def cargar_modelo(ruta: Path = RUTA_MODELO) -> ModeloCargado:
    """Carga el payload una sola vez y comprueba que es compatible."""
    # TODO B3:
    #   - el modelo se carga una sola vez y se reutiliza;
    #   - si el fichero no existe: FileNotFoundError que diga como generarlo
    #     ("uv run entrenar");
    #   - si el payload no es un dict con CLAVES_PAYLOAD, o sus variables no son
    #     exactamente VARIABLES: ModeloIncompatible;
    #   - devuelve ModeloCargado(modelo=..., version=...).
    mensaje_error = "Para generarlo,uv run entrenar"
    if not ruta.exists():
        raise FileNotFoundError(mensaje_error)
    # NOTA IMP:Qué es el payload: es lo que hay dentro del fichero .joblib. En las prácticas anteriores el joblib guardaba solo el modelo.
    # Aquí train.py guarda un diccionario con tres cosas: joblib.dump({"modelo": modelo, "variables": VARIABLES, "version": VERSION_MODELO}, ruta)
    payload = joblib.load(ruta)

    if not isinstance(payload, dict):  # comprobar que es un dict
        raise ModeloIncompatible("el modelo no es un diccionario")

    for clave in CLAVES_PAYLOAD:  # comprobar que es tiene dentro CLAVES_PAYLOAD
        if clave not in payload:
            raise ModeloIncompatible(f"La clave {clave} no está en el payload")

    if (
        payload["variables"] != VARIABLES
    ):  # comprobar que sus variables son exactamente VARIABLES
        raise ModeloIncompatible(
            f"el modelo usa {payload['variables']} y debe usar {VARIABLES}"
        )

    modelo = payload["modelo"]
    version = payload["version"]
    return ModeloCargado(modelo, version)
