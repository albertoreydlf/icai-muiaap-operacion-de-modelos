"""Nota orientativa del examen (HECHO, no tocar).

Uso, desde la carpeta del examen (donde esta compose.yaml):
    uv run --no-project python scripts/nota.py

1) Ejecuta los tests del backend y puntua los bloques A, B y C en proporcion a
   los tests superados.
2) Comprueba el despliegue (bloque D) contra los contenedores que tengas en
   marcha con `docker compose up`. Si no estan levantados, el bloque D sale a 0.

Solo usa la biblioteca estandar de Python.
"""
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BLOQUES = {
    "a": ("A - Proyecto y entorno", 1.5),
    "b": ("B - Datos y preprocesado", 2.5),
    "c": ("C - Contrato, modelo y API", 3.5),
}
PESO_D = 2.5
SOCIO = {
    "edad": 35,
    "meses_antiguedad": 12,
    "visitas_mes": 6,
    "plan": "estandar",
    "cuota_mensual": 42.0,
    "entrenador_personal": "no",
    "quejas_ultimo_anio": 0,
}


def puntuar_tests(extra: list[str]) -> dict:
    orden = ["uv", "run", "pytest", "-q", "-rA", "-p", "no:cacheprovider", "--tb=no", *extra]
    salida = subprocess.run(orden, cwd=RAIZ / "backend", capture_output=True, text=True).stdout
    total, ok = defaultdict(int), defaultdict(int)
    for linea in salida.splitlines():
        coincidencia = re.match(r"^(PASSED|FAILED|ERROR) tests/test_([abc])_", linea)
        if coincidencia:
            estado, bloque = coincidencia.groups()
            total[bloque] += 1
            ok[bloque] += estado == "PASSED"
    return {b: (ok[b], total[b]) for b in BLOQUES}


def leer_api_key() -> str:
    fichero = RAIZ / ".env"
    if not fichero.exists():
        return ""
    for linea in fichero.read_text(encoding="utf-8").splitlines():
        if linea.strip().startswith("API_KEY="):
            return linea.split("=", 1)[1].strip()
    return ""


def peticion(url: str, datos: dict | None = None, cabeceras: dict | None = None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    req = urllib.request.Request(url, data=cuerpo, headers={"Content-Type": "application/json", **(cabeceras or {})})
    try:
        with urllib.request.urlopen(req, timeout=10) as respuesta:
            return respuesta.status, respuesta.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()
    except (urllib.error.URLError, OSError):
        return None, ""


def comprobar_despliegue() -> list[tuple[str, float, bool]]:
    clave = leer_api_key()
    estado, cuerpo = peticion("http://localhost:8000/health")
    backend_vivo = estado == 200 and "ok" in cuerpo

    estado_ok, cuerpo_ok = peticion("http://localhost:8000/predict", SOCIO, {"X-API-Key": clave})
    estado_sin, _ = peticion("http://localhost:8000/predict", SOCIO)
    curl_ok = estado_ok == 200 and "probabilidad_baja" in cuerpo_ok and estado_sin == 401

    estado_front, cuerpo_front = peticion("http://localhost:8501/_stcore/health")
    frontend_vivo = estado_front == 200 and "ok" in cuerpo_front

    codigo = "import urllib.request;print(urllib.request.urlopen('http://backend:8000/health',timeout=5).read().decode())"
    red = subprocess.run(
        ["docker", "compose", "exec", "-T", "frontend", "python", "-c", codigo],
        cwd=RAIZ, capture_output=True, text=True,
    )
    conectados = red.returncode == 0 and "ok" in red.stdout

    return [
        ("Backend en contenedor responde en :8000/health", 0.75, backend_vivo),
        ("POST /predict: 200 con la clave de .env y 401 sin ella", 0.75, curl_ok),
        ("Frontend en contenedor responde en :8501", 0.5, frontend_vivo),
        ("El frontend llega al backend por la red de compose", 0.5, conectados),
    ]


def main() -> int:
    nota = 0.0
    print("Ejecutando tests del backend...")
    resultados = puntuar_tests(sys.argv[1:])
    print("\nBloque                          Tests       Puntos")
    for clave, (nombre, peso) in BLOQUES.items():
        ok, total = resultados[clave]
        puntos = peso * ok / total if total else 0.0
        nota += puntos
        print(f"{nombre:<30} {ok:>3}/{total:<3}    {puntos:4.2f} / {peso}")

    print("\nD - Despliegue con Docker Compose")
    puntos_d = 0.0
    for descripcion, peso, superado in comprobar_despliegue():
        puntos_d += peso if superado else 0.0
        print(f"  [{'x' if superado else ' '}] {descripcion} ({peso})")
    nota += puntos_d
    print(f"{'D - Despliegue':<30} {'':>7}    {puntos_d:4.2f} / {PESO_D}")
    print(f"\n{'NOTA ORIENTATIVA':<30} {'':>7}    {nota:4.2f} / 10")
    return 0


if __name__ == "__main__":
    sys.exit(main())
