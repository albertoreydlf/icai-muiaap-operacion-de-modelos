"""Bloque C - Contratos Pydantic (NO MODIFICAR)."""
import pytest
from pydantic import ValidationError

from gimnasio.schemas import PrediccionSalida, SocioEntrada


def test_c1_socio_valido(caso_ok):
    assert SocioEntrada(**caso_ok).model_dump() == caso_ok


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("edad", 15),
        ("edad", 91),
        ("meses_antiguedad", -1),
        ("visitas_mes", 32),
        ("cuota_mensual", 0),
        ("cuota_mensual", 201),
        ("quejas_ultimo_anio", 21),
    ],
)
def test_c1_fuera_de_rango(caso_ok, campo, valor):
    caso_ok[campo] = valor
    with pytest.raises(ValidationError) as error:
        SocioEntrada(**caso_ok)
    assert error.value.errors()[0]["loc"] == (campo,)


def test_c1_campo_inventado(caso_ok):
    caso_ok["sauna"] = True
    with pytest.raises(ValidationError):
        SocioEntrada(**caso_ok)


@pytest.mark.parametrize("cambio", [{"plan": "oro"}, {"plan": "PREMIUM"}, {"entrenador_personal": "a veces"}])
def test_c1_texto_no_valido(caso_ok, cambio):
    caso_ok.update(cambio)
    with pytest.raises(ValidationError):
        SocioEntrada(**caso_ok)


def test_c1_basico_con_entrenador(caso_ok):
    caso_ok.update(plan="basico", entrenador_personal="si")
    with pytest.raises(ValidationError):
        SocioEntrada(**caso_ok)


def test_c1_salida_valida():
    salida = PrediccionSalida(probabilidad_baja=0.5, riesgo="medio", version_modelo="1.0.0")
    assert salida.riesgo == "medio"


@pytest.mark.parametrize(
    "datos",
    [
        {"probabilidad_baja": 1.5, "riesgo": "alto", "version_modelo": "1"},
        {"probabilidad_baja": 0.5, "riesgo": "regular", "version_modelo": "1"},
        {"probabilidad_baja": 0.5, "riesgo": "medio"},
    ],
)
def test_c1_salida_invalida(datos):
    with pytest.raises(ValidationError):
        PrediccionSalida(**datos)
