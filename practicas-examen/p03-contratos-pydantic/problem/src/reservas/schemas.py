"""Contratos de entrada y salida del modelo (TU).

Las reglas de cada campo estan en la tabla del enunciado.
"""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MAX_HUESPEDES = 6


class ReservaEntrada(BaseModel):
    """Datos de una reserva que recibe el modelo."""

    # TODO 1: rechazar campos que no existan en el contrato. Investiga
    #   model_config = ConfigDict(...) y la opcion `extra`.
    #   Comprobacion: test_schemas.py::test_campo_inventado_se_rechaza
    #recordamos: extra='forbid' dentro de model_config hace que el modelo rechace y lance un ValidationError si recibe algún campo que no esté definido en la clase.
    model_config = ConfigDict(extra='forbid')
        # TODO 2: los 8 campos con su tipo y sus rangos usando Field(ge=, gt=, le=).
    #   `canal` solo admite "web", "agencia" o "telefono": usa Literal.
    #   Los nombres deben coincidir con VARIABLES (data/features.py).
    #   Comprobacion: test_schemas.py::test_valores_fuera_de_rango y test_los_limites_son_validos
    antelacion_dias : int = Field(ge=0,le=365)
    noches : int = Field(ge=1,le=30)
    adultos : int = Field(ge=1,le=4)
    ninos : int = Field(ge=0,le=4)
    precio_noche : float = Field(gt=0,le=1000)
    canal : Literal["web", "agencia", "telefono"]
    cancelaciones_previas : int = Field(ge=0,le=10)
    peticiones_especiales : int = Field(ge=0,le=5)

    # TODO 3: field_validator sobre `canal` en modo "before" (junto con
    #   @classmethod) que quite espacios y pase a minusculas si el valor es un
    #   str. Tiene que ejecutarse ANTES de comprobar el Literal: por eso "before".
    #   Comprobacion: test_schemas.py::test_canal_se_normaliza
    
    @field_validator("canal",mode="before") #solo ve un campo
    @classmethod
    def limpiar(cls,value):
        if isinstance(value,str):
            return value.strip().lower()
        return value #hay que poner esto tmb porque si no es un string no se mete a if y da error
        

    # TODO 4: model_validator en modo "after" que lance ValueError si
    #   adultos + ninos > MAX_HUESPEDES. El mensaje debe incluir
    #   "6 huespedes" (usa la constante). Devuelve self si todo va bien.
    #   Es una regla ENTRE campos: un field_validator no ve los demas campos.
    #   Comprobacion: test_schemas.py::test_capacidad_*
    @model_validator(mode="after") #puede ver varios campos
    def max_huespedes(self):
        if self.adultos + self.ninos > MAX_HUESPEDES:
            raise ValueError({f"{MAX_HUESPEDES} huespedes"}) 
        return self
    pass


class PrediccionSalida(BaseModel):
    """Respuesta del modelo."""

    # TODO 5: probabilidad_cancelacion (float entre 0 y 1) y riesgo
    #   ("bajo", "medio" o "alto"). Validar la salida protege a quien consume
    #   el modelo de un bug nuestro (por ejemplo, devolver 1.3 o "regular").
    #   Comprobacion: test_schemas.py::test_salida_*
    probabilidad_cancelacion : float = Field(ge=0,le=1)
    riesgo : Literal["bajo", "medio", "alto"]

    pass
