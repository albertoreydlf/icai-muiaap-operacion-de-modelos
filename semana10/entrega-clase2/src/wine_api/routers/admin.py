from fastapi import APIRouter, Depends

from wine_api.dependencies import RequestIdDep, SettingsDep
from wine_api.rate_limit import RateLimiterDep
from wine_api.schemas import ClientUsage, ErrorResponse, UsageResponse
from wine_api.security import require_scope

router = APIRouter(
    prefix="/v1/admin",
    tags=["admin"],
    dependencies=[Depends(require_scope("admin"))],  # Todo el router pide admin
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Falta la API key o no es válida.",
        },
        403: {
            "model": ErrorResponse,
            "description": "El cliente no tiene el scope `admin`.",
        },
    },
)


@router.get(
    "/usage",
    summary="Consultar el consumo de cada cliente",
    response_description="Peticiones contadas y límite por minuto de cada cliente.",
)
def read_usage(
    settings: SettingsDep, limiter: RateLimiterDep, request_id: RequestIdDep
) -> UsageResponse:
    """Devuelve cuántas peticiones lleva cada cliente en la ventana actual.

    Solo lo puede usar un cliente con el scope `admin`. Salen ordenados por
    nombre y nunca se devuelve su clave.
    """

    clientes = [
        ClientUsage(
            client=nombre,  # Solo el nombre
            requests_in_window=limiter.usage(nombre),
            limit=config.rate_limit_per_minute,
        )
        for nombre, config in sorted(settings.clients.items())  # por orden de nombre
    ]
    return UsageResponse(clients=clientes, request_id=request_id)
