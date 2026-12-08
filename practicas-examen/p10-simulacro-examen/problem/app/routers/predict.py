"""POST /predict: riesgo de retraso de un envio (C3)."""

from fastapi import APIRouter, Depends

from app.dependencies import ModeloDep
from app.security import verificar_api_key
from envios.inference import predecir
from envios.schemas import EnvioEntrada, PrediccionSalida

# TODO C3a: todas las rutas de este router exigen la API key.
router = APIRouter(tags=["prediccion"], dependencies=[Depends(verificar_api_key)])
# NOTA: Depends(funcion) le dice a FastAPI: "antes de ejecutar la ruta, llama tú a esta función"
# Por qué en dependencies=[...] del router: así se aplica a todas las rutas de ese router sin escribirlo en cada una. Y como /health está en otro router, sigue abierto


# TODO C3b: POST /predict
#   - cuerpo EnvioEntrada, respuesta PrediccionSalida, modelo con ModeloDep;
#   - documenta en `responses` los codigos 401 y 503.
@router.post(
    "/predict",
    summary="Predice el riesgo de retraso de un envio",  # explicaciond de lo q hace
    response_model=PrediccionSalida,  # el response_model mejor en el decorador para tipar la salida,aunque lo hagamos abajo en la funcion
    responses={
        200: {
            "description": "Prediccion realizada correctamente"
        },  # esto no hace falta en el examen,pero son buenas practicas.
        401: {
            "description": "API key incorrecta o ausente"
        },  # docuementamos los codigos de error que puede devolver la ruta
        503: {"description": "Modelo no disponible"},
    },  # documentamos los codigos de error que puede devolver la ruta
)
def predic_envio(entrada: EnvioEntrada, modelo: ModeloDep) -> PrediccionSalida:
    return predecir(
        entrada, modelo
    )  # llamamos a la funcion predecir de inference.py,que devuelve un objeto PrediccionSalida
