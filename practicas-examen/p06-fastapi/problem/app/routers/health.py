"""GET /health: comprobar que la API esta viva (TU)."""
from fastapi import APIRouter

router = APIRouter(tags=["salud"])


# TODO 2: ruta GET /health que devuelva {"status": "ok"}. Anota el tipo de
#   retorno (dict[str, str]) y escribe un docstring: FastAPI lo muestra en /docs.
#   Comprobacion: tests/test_api.py::test_health
@router.get("/health")           # esta funcion responde a GET /health
def health() -> dict[str,str]: # devuelve un diccionario de texto a texto
    """Comprueba que la API esta funcionando."""   # sale en /docs
    return {"status": "ok"}     # FastAPI lo convierte a JSON

#Línea a línea:
#
#@router.get("/health") → es un decorador, como el @lru_cache de la P2: va pegado encima de la función y le añade algo. Aquí le dice a FastAPI: "cuando llegue una petición GET a la dirección /health, ejecuta la función de debajo".
#router → el grupo de rutas de este fichero.
#.get → el método HTTP. GET es para pedir información sin mandar nada. Para mandar datos se usa .post, que es lo del TODO 4.
#"/health" → la dirección.
#def health() -> dict[str, str]: → una función normal. El nombre da igual. No recibe nada porque un GET /health no manda datos. -> dict[str, str] dice que devuelve un diccionario con claves y valores de texto.
#"""...""" → el docstring. FastAPI lo enseña en la página /docs como descripción de la ruta.
#return {"status": "ok"} → devuelves un diccionario normal de Python. FastAPI lo convierte solo a JSON y lo responde con código 200 (todo bien).