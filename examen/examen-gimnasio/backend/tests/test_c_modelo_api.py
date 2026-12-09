"""Bloque C - Modelo y API (NO MODIFICAR).

Ningun test comprueba el texto exacto de un mensaje de error: solo tipos de
excepcion, codigos HTTP y la estructura de las respuestas.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from conftest import CABECERAS, payload_falso
from gimnasio import modelo as mod
from gimnasio.config import VERSION_MODELO
from gimnasio.schemas import SocioEntrada

cliente = TestClient(app, headers=CABECERAS)
anonimo = TestClient(app)


# --- C2: cargar_modelo, clasificar_riesgo y predecir --------------------------------------


def test_c2_cargar_modelo_devuelve_el_payload(modelo_en_disco):
    payload = mod.cargar_modelo()
    assert isinstance(payload, dict)
    assert payload["version"] == VERSION_MODELO
    assert hasattr(payload["modelo"], "predict_proba")


@pytest.mark.parametrize(
    "probabilidad, riesgo",
    [(0.0, "bajo"), (0.29, "bajo"), (0.3, "medio"), (0.59, "medio"), (0.6, "alto"), (1.0, "alto")],
)
def test_c2_clasificar_riesgo(probabilidad, riesgo):
    assert mod.clasificar_riesgo(probabilidad) == riesgo


def test_c2_predecir_con_un_payload_falso(caso_ok):
    resultado = mod.predecir(SocioEntrada(**caso_ok), payload_falso(0.8))
    assert resultado.probabilidad_baja == pytest.approx(0.8)
    assert resultado.riesgo == "alto"
    assert resultado.version_modelo == "test"


def test_c2_predecir_con_el_modelo_real(modelo_en_disco, caso_ok):
    payload = mod.cargar_modelo()
    fiel = dict(caso_ok, visitas_mes=20, meses_antiguedad=100, quejas_ultimo_anio=0)
    descontento = dict(caso_ok, visitas_mes=0, meses_antiguedad=1, quejas_ultimo_anio=5)
    p_fiel = mod.predecir(SocioEntrada(**fiel), payload).probabilidad_baja
    p_descontento = mod.predecir(SocioEntrada(**descontento), payload).probabilidad_baja
    assert 0 <= p_fiel <= 1
    assert p_descontento > p_fiel


# --- C3: API ------------------------------------------------------------------------------


def test_c3_health_publico():
    assert anonimo.get("/health").status_code == 200


def test_c3_predict_con_clave(modelo_en_disco, caso_ok):
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert set(datos) == {"probabilidad_baja", "riesgo", "version_modelo"}
    assert 0 <= datos["probabilidad_baja"] <= 1
    assert datos["riesgo"] in ("bajo", "medio", "alto")


def test_c3_sin_clave_401(caso_ok):
    assert anonimo.post("/predict", json=caso_ok).status_code == 401


def test_c3_clave_incorrecta_401(caso_ok):
    assert anonimo.post("/predict", json=caso_ok, headers={"X-API-Key": "mala"}).status_code == 401


def test_c3_sin_api_key_configurada_401(monkeypatch, caso_ok):
    monkeypatch.delenv("API_KEY", raising=False)
    assert cliente.post("/predict", json=caso_ok).status_code == 401


def test_c3_422_datos_invalidos(caso_ok):
    caso_ok["edad"] = 200
    assert cliente.post("/predict", json=caso_ok).status_code == 422


def test_c3_422_regla_basico(caso_ok):
    caso_ok.update(plan="basico", entrenador_personal="si")
    assert cliente.post("/predict", json=caso_ok).status_code == 422
