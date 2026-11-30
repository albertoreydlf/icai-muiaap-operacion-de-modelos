"""Configuración y secretos del servicio, leídos del entorno o de `.env`.

Todas las variables llevan el prefijo `WINE_API_`. Como ejemplo ya está migrada
`WINE_API_MODE`, que en S9 se leía con `os.environ`. Los tipos complejos
(`WINE_API_CLIENTS`, `WINE_API_CORS_ORIGINS`) se escribirán en JSON.
"""

from typing import Literal

from pydantic import BaseModel, Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Scope = Literal["predict", "admin"]


class ClientConfig(BaseModel):
    """Credencial, permisos y cuota de un cliente de la API."""

    key: SecretStr  # La clave no sale en los logs
    scopes: list[Scope]  # solo predict o admin
    rate_limit_per_minute: int = Field(default=60, gt=0)  # Mínimo 1


class Settings(BaseSettings):
    """Configuración validada al arrancar: si algo es inválido, no arranca."""

    model_config = SettingsConfigDict(
        env_prefix="WINE_API_", env_file=".env", extra="ignore"
    )

    mode: Literal["ready", "unavailable"] = "ready"
    clients: dict[str, ClientConfig] = {}  # sin clientes no entra nadie
    cors_origins: list[str] = ["http://localhost:8501"]  # Solo el front
    docs_enabled: bool = True  # con true se ve /docs

    @field_validator("cors_origins")
    @classmethod
    def rechazar_asterisco(cls, origenes: list[str]) -> list[str]:
        if "*" in origenes:  # Con * entra cualquier web
            raise ValueError("cors_origins no puede llevar '*'")
        return origenes
