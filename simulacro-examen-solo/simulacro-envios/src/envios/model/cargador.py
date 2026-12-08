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


# NOTA: El modelo se guarda como un solo joblib con un diccionario:
# {"modelo": <Pipeline de sklearn>, "variables": [...], "version": "1.0.0"}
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
    try:
        payload = joblib.load(ruta)  # si el fich no existe
    except FileNotFoundError as e:
        raise FileNotFoundError("Para generar el fichero,uv run entrenar") from e

    if not isinstance(payload, dict):  # si no es un dict
        raise ModeloIncompatible("el payload no es un dict")

    for clave in CLAVES_PAYLOAD:
        if clave not in payload:
            raise ModeloIncompatible(f"faltan campos en el modelo {clave}")

    if payload["variables"] != VARIABLES:  # sus variables no son exactamente variables
        raise ModeloIncompatible("sus variables no son exactamente variables")

    modelo = payload["modelo"]
    version = payload["version"]

    return ModeloCargado(modelo=modelo, version=version)
