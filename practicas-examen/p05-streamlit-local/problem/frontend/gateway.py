"""Puente entre el frontend y el backend local (TU).

`app.py` solo conoce `consultar_modelo()` y `Respuesta`. Todo lo que tiene que
ver con Pydantic, el modelo y sus errores se queda aqui, de modo que en la
practica 9 bastara con cambiar este fichero para llamar a la API por HTTP.
"""
from dataclasses import dataclass, field

from pydantic import ValidationError

from reservas.inference import predecir
from reservas.model.artefacto import ArtefactoIncompatible
from reservas.schemas import PrediccionSalida, ReservaEntrada

# Nombres que ve el usuario en el formulario (HECHO)
ETIQUETAS = {
    "antelacion_dias": "Antelación (días)",
    "noches": "Noches",
    "adultos": "Adultos",
    "ninos": "Niños",
    "precio_noche": "Precio por noche (€)",
    "canal": "Canal de reserva",
    "cancelaciones_previas": "Cancelaciones previas",
    "peticiones_especiales": "Peticiones especiales",
}
MENSAJE_MODELO_NO_DISPONIBLE = (
    "El modelo no está disponible en este momento. Inténtalo más tarde o avisa al equipo técnico."
)


@dataclass
class Respuesta:
    """Lo que recibe app.py: o una prediccion, o una lista de mensajes para el usuario (HECHO)."""

    ok: bool
    prediccion: PrediccionSalida | None = None
    errores: list[str] = field(default_factory=list)


def traducir_errores(error: ValidationError) -> list[str]:
    """Convierte los errores de Pydantic en frases con la etiqueta del formulario."""
    # TODO 1: recorre error.errors() y devuelve una frase por error con el
    #   formato "<etiqueta>: <mensaje>".
    #   - La etiqueta sale de ETIQUETAS usando el primer elemento de
    #     detalle["loc"]. Los errores del model_validator tienen loc == ():
    #     para ellos usa "Reserva".
    #   - Pydantic antepone "Value error, " a los ValueError de tus
    #     validadores: quitalo (investiga str.removeprefix).
    #   Comprobacion: tests/test_gateway.py::test_traducir_*
#explicacion pq no se entiende nada:Qué es error.errors(): una lista con un diccionario por cada error. Por ejemplo, 
# con adultos=0 y 4 adultos + 4 niños saldría algo así:
#[
#    {"loc": ("adultos",), "msg": "Input should be greater than or equal to 1", ...},
#    {"loc": (),           "msg": "Value error, Una habitacion admite como maximo 6 huespedes ...", ...},
#]
#"loc" → qué campo ha fallado, dentro de una tupla. El primero es "adultos". En el segundo está vacío () porque es el 
# error del model_validator, que no es de un campo concreto.
#La etiqueta sale de ETIQUETAS (el diccionario de arriba): ETIQUETAS["adultos"] da "Adultos". 
#Si loc está vacío, la etiqueta es "Reserva"
    mensajes = []
    for detalle in error.errors():                       # recorremos la lista de diccionarios
        if detalle["loc"]:                               # si tiene campo.Devuelve p.ej,("adultos",),que es una tupla con el nombre del campo dentro
            etiqueta = ETIQUETAS[detalle["loc"][0]]      # detalle["loc"] devuelve una tupla.Con [0] accedemos a su primer elemento("adultos")
        else:                                            # loc vacio = error del model_validator
            etiqueta = "Reserva"
        texto = detalle["msg"].removeprefix("Value error, ")   # accedo a la clave "msg" del dict,que me devuelve su key(el mensaje)
        #.removeprefix hace lit eso,si empieza por "Value error, " lo quita del string,y si no empieza por eso lo deja igual
        mensajes.append(f"{etiqueta}: {texto}") 
    return mensajes




def consultar_modelo(valores: dict) -> Respuesta:
    """Valida los valores del formulario, llama al modelo y devuelve una Respuesta."""
    # TODO 2:
    #   1) construye ReservaEntrada con los valores; si no son validos, devuelve
    #      Respuesta(ok=False, errores=traducir_errores(...)) SIN llamar al modelo;
    #   2) llama a predecir(); si el modelo no esta disponible
    #      (FileNotFoundError, ArtefactoIncompatible o ValidationError del
    #      manifiesto) devuelve MENSAJE_MODELO_NO_DISPONIBLE. Nunca muestres al
    #      usuario el texto de la excepcion: puede contener rutas internas;
    #   3) si todo va bien, Respuesta(ok=True, prediccion=...).
    #   Comprobacion: tests/test_gateway.py::test_consulta_* y test_modelo_no_disponible_*
    try:
        campos = ReservaEntrada(**valores)
    except ValidationError as error:
        return Respuesta(ok=False, errores = traducir_errores(error))

    try: 
        prediction = predecir(campos)
        return Respuesta(ok=True, prediccion = prediction) #no es prediction.prediccion_salida porque prediccion = debe de devolver el objeto entero(objeto PrediccionSalida,con sus campos,no solo el campo de la prob numerica)
    except (FileNotFoundError, ArtefactoIncompatible, ValidationError):
        #return MENSAJE_MODELO_NO_DISPONIBLE        MAL!debe devolver un obj del tipo "Respuesta".Además,
        #errores: list[str] = field(default_factory=list), por lo que MENSAJE_MODELO_NO_DISPONIBLE debe ir dentro de una lista
        return Respuesta(ok=False, errores=[MENSAJE_MODELO_NO_DISPONIBLE] )

