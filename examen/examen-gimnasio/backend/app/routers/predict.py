"""POST /predict: riesgo de baja de un socio (requiere API key)."""
from fastapi import APIRouter, Depends

from app.security import verificar_api_key
from gimnasio.modelo import cargar_modelo, predecir
from gimnasio.schemas import PrediccionSalida, SocioEntrada

router = APIRouter(tags=["prediccion"], dependencies=[Depends(verificar_api_key)])


@router.post(
    "/predict",
    summary="Predecir riesgo de baja",
    responses={401: {"description": "API key incorrecta o ausente"}},
)
def predict(entrada: SocioEntrada) -> PrediccionSalida:
    # TODO C4
    modelo = cargar_modelo()
#{"modelo": <modelo de sklearn>, "variables": [...], "version": "1.0.0"}
    return predecir(entrada=entrada,payload=modelo)

    #return PrediccionSalida(probabilidad_baja=, riesgo=, version_modelo= )
