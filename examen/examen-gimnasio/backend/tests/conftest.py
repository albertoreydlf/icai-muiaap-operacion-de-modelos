"""Fixtures comunes (NO MODIFICAR)."""
from dataclasses import dataclass

import pytest

from gimnasio import modelo as mod
from gimnasio.config import RUTA_MODELO
from gimnasio.datos import VARIABLES

CLAVE_TEST = "clave-de-test"
CABECERAS = {"X-API-Key": CLAVE_TEST}

CASO_OK = {
    "edad": 35,
    "meses_antiguedad": 12,
    "visitas_mes": 6,
    "plan": "estandar",
    "cuota_mensual": 42.0,
    "entrenador_personal": "no",
    "quejas_ultimo_anio": 0,
}


@pytest.fixture(autouse=True)
def api_key_de_test(monkeypatch):
    """Todos los tests se ejecutan con API_KEY=clave-de-test, haya o no un .env."""
    monkeypatch.setenv("API_KEY", CLAVE_TEST)


@pytest.fixture(scope="session")
def modelo_en_disco():
    """Garantiza que existe models/modelo_bajas.joblib (equivale a uv run python -m gimnasio.modelo)."""
    if not RUTA_MODELO.exists():
        modelo, _ = mod.entrenar()
        mod.guardar(modelo)
    return RUTA_MODELO


@pytest.fixture
def caso_ok():
    return dict(CASO_OK)


@dataclass
class ModeloFalso:
    """Doble de prueba: siempre devuelve la misma probabilidad."""

    probabilidad: float

    def predict_proba(self, fila):
        return [[1 - self.probabilidad, self.probabilidad]]


def payload_falso(probabilidad: float = 0.8) -> dict:
    return {"modelo": ModeloFalso(probabilidad), "variables": VARIABLES, "version": "test"}
