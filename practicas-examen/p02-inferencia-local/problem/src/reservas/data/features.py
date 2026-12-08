"""Variables del modelo y preparacion de la entrada (TU)."""
import pandas as pd

NUMERICAS = [
    "antelacion_dias",
    "noches",
    "adultos",
    "ninos",
    "precio_noche",
    "cancelaciones_previas",
    "peticiones_especiales",
]
CATEGORICAS = ["canal"]
# Orden exacto de columnas con el que se entreno el modelo (HECHO, lo usa train.py)
VARIABLES = NUMERICAS + CATEGORICAS


def validar_campos(datos: dict) -> None:
    """Lanza ValueError si faltan variables o sobran campos."""
    # TODO: calcula que variables de VARIABLES no estan en `datos` y que claves
    #   de `datos` no estan en VARIABLES. Si hay alguna, lanza ValueError con un
    #   mensaje que incluya sus nombres (el usuario tiene que saber que corregir).
    #   Comprobacion: tests/test_features.py::test_validar_campos_*
    #comprobar que algo no esté en una lista O diccionario :not in
    variables_sobrantes = []
    for clave in datos:
        if clave not in VARIABLES:
            variables_sobrantes.append(clave)

    variables_faltantes = []
    for variable in VARIABLES:
        if variable not in datos:
            variables_faltantes.append(variable)

    mensaje = ""
    if len(variables_sobrantes) > 0:
        mensaje += f"sobran los campos {variables_sobrantes} "

    if len(variables_faltantes)>0:
        mensaje += f"faltan los campos {variables_faltantes}"

    if mensaje:
        raise ValueError(mensaje)




def preparar_fila(datos: dict) -> pd.DataFrame:
    """Devuelve un DataFrame de una fila con las columnas en el orden de VARIABLES."""
    # TODO: valida los campos y construye un pd.DataFrame de UNA fila con
    #   columns=VARIABLES. El modelo se entreno con ese orden: un diccionario
    #   puede llegar desordenado y no debe importar.
    #   Comprobacion: tests/test_features.py::test_preparar_fila_*
    validar_campos(datos)
    valores = []
    for variable in VARIABLES:
        valores.append(datos[variable])
    df = pd.DataFrame([valores],columns=VARIABLES)
    return df
