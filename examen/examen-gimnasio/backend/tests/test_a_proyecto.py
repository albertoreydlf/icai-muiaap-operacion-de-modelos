"""Bloque A - Proyecto y entorno (NO MODIFICAR)."""
import tomllib

from conftest import CLAVE_TEST
from gimnasio.config import RAIZ

RAIZ_EXAMEN = RAIZ.parent  # carpeta que contiene backend/, frontend/ y compose.yaml

DEPENDENCIAS = ["fastapi", "uvicorn", "pandas", "scikit-learn", "joblib", "pydantic", "python-dotenv"]
DESARROLLO = ["pytest", "httpx"]


def pyproject():
    with open(RAIZ / "pyproject.toml", "rb") as fichero:
        return tomllib.load(fichero)


def test_a1_proyecto_creado_con_uv():
    assert (RAIZ / "uv.lock").exists(), "Falta uv.lock: anade las dependencias con uv add"
    assert (RAIZ / ".python-version").read_text(encoding="utf-8").strip().startswith("3.12")
    assert pyproject()["project"]["name"] == "gimnasio"


def test_a1_dependencias_del_proyecto():
    dependencias = " ".join(pyproject()["project"]["dependencies"])
    for paquete in DEPENDENCIAS:
        assert paquete in dependencias, f"Falta {paquete} en dependencies"


def test_a1_dependencias_de_desarrollo():
    datos = pyproject()
    principales = " ".join(datos["project"]["dependencies"])
    desarrollo = " ".join(datos.get("dependency-groups", {}).get("dev", []))
    for paquete in DESARROLLO:
        assert paquete in desarrollo, f"Falta {paquete} en el grupo dev"
        assert paquete not in principales, f"{paquete} solo se usa para desarrollar"


def test_a2_gitignore():
    lineas = [linea.strip() for linea in (RAIZ_EXAMEN / ".gitignore").read_text(encoding="utf-8").splitlines()]
    for patron in [".venv", "models/", ".env"]:
        assert patron in lineas, f"Falta {patron} en .gitignore"


def test_a2_env_example():
    contenido = (RAIZ_EXAMEN / ".env.example").read_text(encoding="utf-8")
    assert "API_KEY=" in contenido
    assert CLAVE_TEST not in contenido
