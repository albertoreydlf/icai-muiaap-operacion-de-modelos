"""S10.7 — Prueba de carga de la Wine Quality API con Locust.

Con la API arrancada en otra terminal (`uv run fastapi dev`), desde este
directorio:

    LOCUST_API_KEY=<clave-del-cliente> uv run --group load locust \\
      -f locustfile.py --headless -u 20 -r 5 -t 1m \\
      --host http://127.0.0.1:8000 --csv reports/s10

Locust cuenta los `429` como fallos: en `reports/s10_stats.csv`, el porcentaje
de fallos de `POST /v1/predictions` es el porcentaje que ha frenado el límite.
"""

import os

from locust import HttpUser, between, task

# Payload propio del cliente de carga: no importa código del servidor.
VALID_FEATURES = {
    "fixed_acidity": 7.4,
    "volatile_acidity": 0.7,
    "citric_acid": 0.0,
    "residual_sugar": 1.9,
    "chlorides": 0.076,
    "free_sulfur_dioxide": 11.0,
    "total_sulfur_dioxide": 34.0,
    "density": 0.9978,
    "ph": 3.51,
    "sulphates": 0.56,
    "alcohol": 9.4,
}
INVALID_FEATURES = {**VALID_FEATURES, "ph": 7.0}


class WineApiUser(HttpUser):
    wait_time = between(0.5, 2)

    def on_start(self) -> None:
        clave = os.environ["LOCUST_API_KEY"]  # La clave sale del entorno
        self.client.headers["X-API-Key"] = clave  # y va en todas las peticiones

    @task(8)
    def predict(self) -> None:
        self.client.post("/v1/predictions", json={"features": VALID_FEATURES})

    @task(1)
    def predecir_invalido(self) -> None:
        with self.client.post(
            "/v1/predictions",
            json={"features": INVALID_FEATURES},
            name="/v1/predictions [422]",  # Sale en otra fila
            catch_response=True,
        ) as respuesta:
            if respuesta.status_code == 422:  # Aquí el 422 es lo bueno
                respuesta.success()
            else:
                respuesta.failure(f"Esperaba 422 y llegó {respuesta.status_code}")

    @task(1)
    def health(self) -> None:
        self.client.get("/health")
