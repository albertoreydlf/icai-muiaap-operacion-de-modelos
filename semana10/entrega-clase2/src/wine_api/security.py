"""Autenticación por API key y autorización por scopes.

- Autenticación (401): ¿quién llama? La clave de `X-API-Key` debe coincidir con
  la de algún cliente configurado.
- Autorización (403): ¿qué puede hacer? El cliente debe tener el scope que
  exige el router.

La clave nunca se devuelve ni se registra en los logs.
"""

import logging
import secrets
from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated

from fastapi import Security
from fastapi.security import APIKeyHeader

from wine_api.dependencies import RequestIdDep, SettingsDep
from wine_api.errors import AuthenticationError, PermissionDeniedError
from wine_api.settings import Scope

logger = logging.getLogger("wine_api.security")

API_KEY_HEADER = "X-API-Key"

api_key_header = APIKeyHeader(
    name=API_KEY_HEADER,
    auto_error=False,  # El error lo lanzo yo
    description="API key del cliente. Se manda en la cabecera `X-API-Key`.",
)


@dataclass(frozen=True)
class AuthenticatedClient:
    """Cliente ya autenticado. No guarda la clave: no la necesita nadie más."""

    name: str
    scopes: frozenset[str]
    rate_limit_per_minute: int


def authenticate_client(
    settings: SettingsDep,
    request_id: RequestIdDep,
    api_key: Annotated[str | None, Security(api_key_header)] = None,
) -> AuthenticatedClient:
    """Identifica al cliente por su API key o lanza `AuthenticationError`."""

    cliente_encontrado = None
    if api_key is not None:
        clave_enviada = api_key.encode()  # Paso a bytes para comparar
        for nombre, config in settings.clients.items():
            clave_real = config.key.get_secret_value().encode()
            if secrets.compare_digest(clave_enviada, clave_real):  # Sin ==
                cliente_encontrado = AuthenticatedClient(
                    name=nombre,
                    scopes=frozenset(config.scopes),
                    rate_limit_per_minute=config.rate_limit_per_minute,
                )
    if cliente_encontrado is None:
        # Apunto el intento sin la clave
        logger.warning("Rejected API key", extra={"request_id": request_id})
        raise AuthenticationError()
    return cliente_encontrado


ClientDep = Annotated[AuthenticatedClient, Security(authenticate_client)]


def require_scope(scope: Scope) -> Callable[..., AuthenticatedClient]:
    """Crea una dependencia que exige `scope`; se declara en el `APIRouter`."""

    def comprobar_scope(client: ClientDep) -> AuthenticatedClient:
        if scope not in client.scopes:  # Sin permiso va un 403
            raise PermissionDeniedError()
        return client

    return comprobar_scope
