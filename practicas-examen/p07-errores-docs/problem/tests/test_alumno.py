"""Tests escritos por ti (TODO 4). Este es el unico fichero de tests que debes editar.

Tienes ejemplos de todo lo que necesitas en tests/test_errores.py y
tests/test_api.py.
"""
from fastapi.testclient import TestClient

import app.dependencies as dependencias
from app.main import app
from conftest import ModeloFalso
from reservas.model.artefacto import Artefacto, Manifiesto
from reservas.schemas import EJEMPLO_RESERVA

cliente = TestClient(app)


def test_alumno_503_si_falta_el_modelo(monkeypatch):
    # TODO 4a: con monkeypatch.setattr, sustituye dependencias.cargar_modelo
    #   por una funcion que lance FileNotFoundError. Despues haz POST /predict
    #   con EJEMPLO_RESERVA y comprueba el codigo 503 y el detail.
    def falla():                                                    # funcion falsa que hace como si no estuviera el modelo
        raise FileNotFoundError("no esta el modelo")
        monkeypatch.setattr(dependencias, "cargar_modelo", falla)   # cargar_modelo pasa a ser falla, solo en este test
        respuesta = cliente.post("/predict", json=EJEMPLO_RESERVA)  # mando una reserva correcta
        assert respuesta.status_code == 503                         # tiene que dar 503
        assert respuesta.json() == {"detail": "Modelo no disponible"}   # y ese mensaje exacto


def test_alumno_el_ejemplo_de_docs_funciona():
    # TODO 4b: comprueba que el ejemplo que ve el usuario en /docs es valido.
    #   Sustituye la dependencia obtener_artefacto con app.dependency_overrides
    #   por un Artefacto con ModeloFalso(0.1) y un Manifiesto cualquiera, haz
    #   POST /predict con EJEMPLO_RESERVA y comprueba 200 y riesgo "bajo".
    #   Limpia los overrides al terminar (try/finally), aunque el test falle.
    def artefacto_falso():                                   # devuelve un artefacto con un modelo de mentira
        manifiesto = Manifiesto(
            version_modelo="test",
            fecha_entrenamiento="2026-01-01T00:00:00Z",
            variables=[],
            metricas={},
            version_sklearn="-",
        )
        return Artefacto(modelo=ModeloFalso(0.1), manifiesto=manifiesto)   # siempre da 0.1

    app.dependency_overrides[dependencias.obtener_artefacto] = artefacto_falso   # la API usa el falso en vez del real
    try:
        respuesta = cliente.post("/predict", json=EJEMPLO_RESERVA)   # mando el ejemplo de /docs
        assert respuesta.status_code == 200                          # tiene que ir bien
        assert respuesta.json()["riesgo"] == "bajo"                  # 0.1 es menor que 0.3, asi que bajo
    finally:
        app.dependency_overrides.clear() 
