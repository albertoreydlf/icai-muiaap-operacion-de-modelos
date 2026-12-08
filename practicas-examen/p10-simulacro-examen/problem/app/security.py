"""Autenticacion con la cabecera X-API-Key (C2)."""

import secrets
from typing import Annotated

from fastapi import Header, HTTPException, status

from app.config import obtener_api_key

MENSAJE_NO_AUTORIZADO = "API key incorrecta o ausente"


def verificar_api_key(x_api_key: Annotated[str | None, Header()] = None) -> None:
    """401 si no hay clave configurada, si falta la cabecera o si no coincide."""
    # TODO C2: 401 con detail=MENSAJE_NO_AUTORIZADO en los tres casos.
    #   Compara de forma segura.

    api_key = obtener_api_key()  # si no hay clave configurada

    if (
        api_key is None or x_api_key is None
    ):  # no hay clave configurada (1º) o no hay cabecera==x_pi_key is none(2º)
        raise HTTPException(status_code=401, detail=MENSAJE_NO_AUTORIZADO)
    # if api_key != x_api_key: NO VALE!! el enunciado pide comparacion segura,secrets.compare_digest() con .encode_()
    if not secrets.compare_digest(
        x_api_key.encode(), api_key.encode()
    ):  # pasa las claves a bytes y las compara.Si no son iguales,excepcion
        raise HTTPException(status_code=401, detail=MENSAJE_NO_AUTORIZADO)
