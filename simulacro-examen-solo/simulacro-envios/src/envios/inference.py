"""Inferencia: de un EnvioEntrada validado a un PrediccionSalida validado (B4)."""

from envios.data.features import preparar_fila
from envios.model.cargador import ModeloCargado, cargar_modelo
from envios.schemas import EnvioEntrada, PrediccionSalida

UMBRAL_RIESGO = 0.35
UMBRAL_RETRASO = 0.65


def clasificar_nivel(probabilidad: float) -> str:
    """Devuelve "a_tiempo" si p < 0.35, "riesgo" si p < 0.65 y "retraso_probable" en el resto."""
    # TODO B4a
    if probabilidad < UMBRAL_RIESGO:
        return "a_tiempo"
    elif probabilidad < UMBRAL_RETRASO:
        return "riesgo"
    else:
        return "retraso_probable"


def predecir(
    entrada: EnvioEntrada, modelo: ModeloCargado | None = None
) -> PrediccionSalida:
    """Probabilidad de retraso y nivel. Si no se pasa `modelo`, se carga el de disco."""
    # TODO B4b: usa preparar_fila(...) con los datos de la entrada y la
    #   probabilidad de la clase 1 (retraso). Redondea a 4 decimales.

    # en fetaures.py tenemos la funcion:
    # def preparar_fila(datos: dict) -> pd.DataFrame:
    # """DataFrame de una fila con las columnas en el orden de VARIABLES."""
    # return pd.DataFrame([[datos[v] for v in VARIABLES]], columns=VARIABLES)
    if modelo is None:
        modelo = cargar_modelo()

    fila = preparar_fila(
        entrada.model_dump()
    )  # preparar fila tiene q recibir un dict y entrada es un obj de pydantic.Lo convirto a dict con eso
    prob = round(
        float(modelo.modelo.predict_proba(fila)[0][1]), 4
    )  # modelo es un obj de ModeloCargado que tiene ModeloCargado(modelo,version)
    version = modelo.version
    nivel = clasificar_nivel(prob)

    return PrediccionSalida(
        probabilidad_retraso=prob, nivel=nivel, version_modelo=version
    )
