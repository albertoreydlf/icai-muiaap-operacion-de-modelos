"""Bloque B - Lectura, limpieza y codificacion de datos (NO MODIFICAR)."""
import math

import pandas as pd
import pytest

from gimnasio import datos
from gimnasio.config import RUTA_DATOS

FILAS_CSV = 1500
FILAS_LIMPIAS = 1470  # 1500 - 30 filas sin "baja"


def pequeno():
    """Cinco socios con todos los problemas que hay que limpiar."""
    return pd.DataFrame(
        {
            "id_socio": ["S1", "S2", "S3", "S4", "S5"],
            "edad": [30, 40, 50, 60, 25],
            "meses_antiguedad": [10, 20, 30, 40, 5],
            "visitas_mes": [10.0, math.nan, 4.0, 6.0, 8.0],
            "plan": ["Basico", " ESTANDAR ", "premium", " PREMIUM ", "basico"],
            "cuota_mensual": [20.0, 40.0, math.nan, 30.0, 50.0],
            "entrenador_personal": ["no", " SI", "No", "no", "no"],
            "quejas_ultimo_anio": [0, 1, 2, 3, 4],
            "baja": [0.0, 1.0, 0.0, 1.0, math.nan],
        }
    )


# --- B1: cargar_datos ------------------------------------------------------------------


def test_b1_carga_el_csv():
    cargado = datos.cargar_datos(RUTA_DATOS)
    assert isinstance(cargado, pd.DataFrame)
    assert cargado.shape == (FILAS_CSV, 9)


def test_b1_columna_que_falta(tmp_path):
    ruta = tmp_path / "sin_plan.csv"
    pequeno().drop(columns=["plan"]).to_csv(ruta, index=False)
    with pytest.raises(ValueError):
        datos.cargar_datos(ruta)


# --- B2: normalizar_texto y limpiar -------------------------------------------------------


@pytest.mark.parametrize("texto, esperado", [(" PREMIUM ", "premium"), ("Si", "si"), ("basico", "basico")])
def test_b2_normalizar_texto(texto, esperado):
    assert datos.normalizar_texto(texto) == esperado


def test_b2_limpiar_quita_filas_sin_baja():
    limpio = datos.limpiar(pequeno())
    assert list(limpio["id_socio"]) == ["S1", "S2", "S3", "S4"]


def test_b2_limpiar_rellena_nulos_con_la_mediana():
    limpio = datos.limpiar(pequeno())
    # Medianas calculadas tras quitar la fila sin "baja": visitas [10, 4, 6] -> 6; cuota [20, 40, 30] -> 30
    assert limpio["visitas_mes"].iloc[1] == 6
    assert limpio["cuota_mensual"].iloc[2] == 30
    assert limpio[datos.COLUMNAS_CON_NULOS].isna().sum().sum() == 0


def test_b2_limpiar_normaliza_textos():
    limpio = datos.limpiar(pequeno())
    assert list(limpio["plan"]) == ["basico", "estandar", "premium", "premium"]
    assert list(limpio["entrenador_personal"]) == ["no", "si", "no", "no"]


def test_b2_limpiar_no_modifica_el_original():
    original = pequeno()
    datos.limpiar(original)
    assert original.shape == (5, 9)
    assert original["visitas_mes"].isna().sum() == 1


def test_b2_limpiar_el_csv_completo():
    limpio = datos.limpiar(datos.cargar_datos(RUTA_DATOS))
    assert len(limpio) == FILAS_LIMPIAS
    assert limpio[datos.COLUMNAS_OBLIGATORIAS].isna().sum().sum() == 0
    assert set(limpio["plan"]) == set(datos.PLANES)


# --- B3: codificar ------------------------------------------------------------------------


def test_b3_codificar_devuelve_las_variables_en_orden():
    codificado = datos.codificar(datos.limpiar(pequeno()))
    assert list(codificado.columns) == datos.VARIABLES


def test_b3_codificar_convierte_textos_en_numeros():
    codificado = datos.codificar(datos.limpiar(pequeno()))
    assert list(codificado["plan"]) == [0, 1, 2, 2]
    assert list(codificado["entrenador_personal"]) == [0, 1, 0, 0]


def test_b3_codificar_sirve_para_una_fila_de_la_api():
    fila = pd.DataFrame([{"edad": 30, "meses_antiguedad": 5, "visitas_mes": 3, "plan": "premium",
                          "cuota_mensual": 70.0, "entrenador_personal": "si", "quejas_ultimo_anio": 1}])
    codificado = datos.codificar(fila)
    assert codificado.iloc[0].tolist() == [30, 5, 3, 2, 70.0, 1, 1]
