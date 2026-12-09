# Examen final - Operación de Modelos

Máster Universitario en Inteligencia Artificial Aplicada (MUIAAp) · Comillas ICAI

**Duración: 2 horas.** Individual. Puedes consultar la documentación oficial
(uv, pandas, Pydantic, FastAPI, Docker) e internet.

## Contexto

Una cadena de gimnasios quiere saber qué socios tienen más riesgo de **darse de
baja** para ofrecerles algo antes de que se vayan. Tienes un histórico de
socios en un CSV (datos **sintéticos**, con errores de calidad a propósito) y
una interfaz en Streamlit ya hecha.

Tu trabajo: preparar los datos y el modelo, exponerlo en una API protegida y
**desplegar backend y frontend en dos contenedores conectados entre sí**.

```
                docker compose (compose.yaml, HECHO)
   ┌──────────────────────────┐          ┌──────────────────────────────┐
   │ frontend  :8501 (HECHO)  │ ──HTTP──>│ backend  :8000  (TU Dockerfile)│
   │ Streamlit + cliente_api  │ X-API-Key│ FastAPI + modelo              │
   └──────────────────────────┘          └──────────────────────────────┘
                                                    ^
                     curl desde otra terminal ──────┘
```

## Material

```
compose.yaml          los dos servicios y su conexión              (HECHO, no tocar)
.gitignore            incompleto                                    (A2)
backend/
  (sin pyproject.toml: lo creas tú con uv)                          (A1)
  pytest.ini          configuración de pytest                       (HECHO)
  Dockerfile          solo comentarios con los pasos                (D1)
  data/socios_gimnasio.csv
  gimnasio/
    config.py         rutas y versión                               (HECHO)
    datos.py          leer, limpiar y codificar                     (B1-B3)
    schemas.py        contratos Pydantic                            (C1)
    modelo.py         entrenar (HECHO), cargar y predecir           (C2)
  app/
    main.py, config.py, routers/health.py                           (HECHO)
    security.py       API key                                       (C3)
    routers/predict.py  POST /predict                               (C4)
  tests/              test_a_*, test_b_*, test_c_*                  (HECHO, no tocar)
frontend/             app.py, cliente_api.py, Dockerfile            (HECHO, no tocar)
scripts/nota.py       nota orientativa                              (HECHO)
evidencias/EVIDENCIAS.md  plantilla para pegar tus salidas          (rellenar)
```

En el código, cada hueco está marcado solo con su etiqueta (`# TODO B1`,
`# TODO C2`...). **Lo que hay que hacer en cada uno está en este enunciado.**

## Bloque A - Proyecto y entorno (1,5 puntos)

El código del backend está en `backend/`, pero **no es todavía un proyecto**:
no tiene `pyproject.toml`, ni entorno, ni dependencias.

**A1. Crea el proyecto con `uv`** dentro de `backend/`:

1. Inicialízalo con `uv init`: el proyecto se llama `gimnasio` y usa
   **Python 3.12** (investiga las opciones `--name` y `--python` de `uv init`).
   Hace falta 3.12 porque la imagen de Docker del bloque D es
   `python:3.12-slim`.
2. Añade con `uv add` las dependencias del proyecto:
   `fastapi`, `uvicorn`, `pandas`, `scikit-learn`, `joblib`, `pydantic` y
   `python-dotenv`.
3. Añade como dependencias **de desarrollo** `pytest` y `httpx`.

`uv init` crea también un `main.py` de ejemplo en `backend/`: puedes borrarlo.
Comprueba que se han creado `pyproject.toml`, `uv.lock` y `.python-version`, y
que ya puedes ejecutar los tests:

```bash
cd backend
uv run pytest            # tras A1: los tests de A1 en verde, el resto en rojo
```

> Si la carpeta del examen no está dentro de un repositorio git, `uv init`
> crea uno en `backend/`. Puedes evitarlo con `--vcs none`.

**A2.** En la carpeta del examen (donde está `compose.yaml`):

- completa `.gitignore` para que excluya `models/` y `.env`;
- crea `.env.example` con la variable `API_KEY` y un valor de ejemplo.
  `compose.yaml` lee `API_KEY` de un fichero `.env` en esta carpeta: cópialo a
  `.env` con tu clave.

Tests: `tests/test_a_proyecto.py`. Nota orientativa en cualquier momento, desde
la carpeta del examen:

```bash
uv run --no-project python scripts/nota.py
```

## Bloque B - Datos y preprocesado (2,5 puntos)

Todo está en `backend/gimnasio/datos.py`. Las constantes (`PLANES`,
`SI_NO`, `VARIABLES`...) ya están definidas. Las funciones se usan dos veces:
`entrenar()` (ya hecha) las aplica al CSV, y `predecir()` reutiliza
`codificar()` con la fila que llega a la API.

El CSV tiene estos problemas:

| Problema | Ejemplo |
|---|---|
| Nulos en `visitas_mes` y `cuota_mensual` | celda vacía |
| Textos con mayúsculas y espacios | `" PREMIUM "`, `"Si"`, `"ESTANDAR "` |
| Filas sin valor en `baja` (el objetivo) | celda vacía |

**B1. `cargar_datos(ruta)`:** lee el CSV con pandas y devuelve el DataFrame.
Antes de devolverlo, recorre la lista `COLUMNAS_OBLIGATORIAS` y,
si alguna columna no está en el DataFrame, lanza un `ValueError` (el mensaje
lo eliges tú).

**B2. `normalizar_texto(valor)` y `limpiar(datos)`.**

- `normalizar_texto(valor)` devuelve el texto sin espacios en los extremos y en
  minúsculas: `" PREMIUM "` → `"premium"`.
- `limpiar(datos)` trabaja sobre una **copia** del DataFrame (el original no
  debe cambiar), sigue **este orden** y devuelve la copia:
  1. quita las filas sin valor en `baja` (la constante `OBJETIVO`);
  2. recorre `COLUMNAS_CON_NULOS`, y rellena los nulos de cada columna
     con su **mediana**;
  3. normaliza las columnas `plan` y `entrenador_personal` con
     `normalizar_texto`.

> Pista (paso 3): una columna se transforma con una función de Python usando
> `serie.apply(funcion)`.

**B3. `codificar(datos)`:** convierte los textos en números y devuelve solo
las columnas de `VARIABLES`, en ese orden. La conversión de `plan` ya está
hecha en el código (`basico` → 0, `estandar` → 1, `premium` → 2). Tú haz la de
`entrenador_personal` con el diccionario `SI_NO` (`no` → 0, `si` → 1), igual
que la de `plan`, y devuelve `codificado[VARIABLES]`.

Cuando termines el bloque B ya puedes entrenar y guardar el modelo:
`uv run python -m gimnasio.modelo`.

Tests: `tests/test_b_datos.py`.

## Bloque C - Contrato, modelo y API (3,5 puntos)

### C1. `SocioEntrada` y `PrediccionSalida` (`gimnasio/schemas.py`)

`SocioEntrada` es un `BaseModel` con estos campos:

| Campo | Tipo | Regla |
|---|---|---|
| `edad` | entero | de 16 a 90 |
| `meses_antiguedad` | entero | de 0 a 240 |
| `visitas_mes` | entero | de 0 a 31 |
| `plan` | texto | solo `basico`, `estandar` o `premium` |
| `cuota_mensual` | decimal | mayor que 0 y como máximo 200 |
| `entrenador_personal` | texto | solo `si` o `no` |
| `quejas_ultimo_anio` | entero | de 0 a 20 |

- No se admiten campos que no estén en la tabla:
- **Regla entre campos** : si
  `plan == "basico"` y `entrenador_personal == "si"`, lanza un `ValueError`
  (el mensaje lo eliges tú). Si todo es correcto, devuelve `self`.

`PrediccionSalida` es un `BaseModel` con:

| Campo | Tipo | Regla |
|---|---|---|
| `probabilidad_baja` | decimal | entre 0 y 1 |
| `riesgo` | texto | solo `bajo`, `medio` o `alto` |
| `version_modelo` | texto | |

### C2. `gimnasio/modelo.py`

`entrenar()` y `guardar()` ya están hechas. `guardar()` escribe con `joblib`
un diccionario (lo llamamos *payload*):
`{"modelo": <modelo de sklearn>, "variables": [...], "version": "1.0.0"}`.

- `cargar_modelo(ruta)`: carga el modelo y lo devuelve.
- `clasificar_riesgo(probabilidad)`: devuelve `"bajo"` si es menor que
  `UMBRAL_MEDIO` (0,3), `"medio"` si es menor que `UMBRAL_ALTO` (0,6) y
  `"alto"` en el resto.
- `predecir(entrada, payload)`:
  1. convierte la entrada en un DataFrame de una fila:
  2. pásalo por `codificar()` (la misma función del entrenamiento);
  3. devuelve un `PrediccionSalida` con la probabilidad redondeada a 4
     decimales, el riesgo de `clasificar_riesgo()` y la version del modelo`.

### C3. `app/security.py`

`verificar_api_key()` recibe la cabecera `X-API-Key` en `x_api_key` y ya
tiene en `esperada` la clave configurada (`API_KEY`). Tiene que lanzar el
`HTTPException` con código 401 (está escrito en un comentario: complétalo con
el mensaje que quieras en `detail`) si se cumple **cualquiera** de estas
condiciones:

- `esperada` es `None` (no hay clave configurada);
- `x_api_key` es `None` (no llega la cabecera);
- las dos claves no coinciden.

Para comparar las claves usa `secrets.compare_digest()` y pasa las variables con `encode()`,
que devuelve `True` si son iguales (y no da pistas por el tiempo que tarda,
como sí podría hacer `==`). Si la clave es correcta, la función no devuelve
nada.

### C4. `app/routers/predict.py`

El router (protegido con la API key) y el decorador de `POST /predict` ya
están hechos. Escribe el cuerpo de `predict(entrada)`: carga el modelo con
`cargar_modelo()` y devuelve `predecir(entrada, payload)`.

Tests: `tests/test_c_contrato.py` y `tests/test_c_modelo_api.py`. Ningún test
comprueba el texto de tus mensajes de error: solo el tipo de excepción y los
códigos HTTP.

## Bloque D - Despliegue con Docker Compose (2,5 puntos)

**D1. Escribe `backend/Dockerfile`.** El fichero solo tiene comentarios con los pasos. Usa
`frontend/Dockerfile` como modelo. La imagen debe:

1. partir de `python:3.12-slim`;
2. tener `uv` (cópialo de `ghcr.io/astral-sh/uv:0.10`, como en el frontend);
3. trabajar en `/app` y copiar ahí el contenido de `backend/` (`COPY . .`;
   `.dockerignore` ya deja fuera `.venv`, `models` y `tests`);
4. instalar **solo** las dependencias de ejecución: `uv sync --frozen --no-dev`
   (tiene que ir **después** de copiar `pyproject.toml` y `uv.lock`);
5. entrenar el modelo al construir la imagen:
   `uv run --no-dev python -m gimnasio.modelo`;
6. exponer el puerto 8000;
7. arrancar `uv run --no-dev uvicorn app.main:app --host 0.0.0.0 --port 8000`.

Pruébala sola antes de usar compose:

```bash
docker build -t gimnasio-backend ./backend
docker run --rm -p 8000:8000 -e API_KEY=prueba gimnasio-backend
```

**D2. Despliega los dos contenedores** desde la carpeta del examen:

```bash
docker compose up --build
```

**D3. Desde otra terminal**, comprueba el backend con `curl`:

```bash
curl -s http://localhost:8000/health
curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -H "X-API-Key: <TU_CLAVE>" \
  -d '{"edad": 35, "meses_antiguedad": 12, "visitas_mes": 6, "plan": "estandar", "cuota_mensual": 42.0, "entrenador_personal": "no", "quejas_ultimo_anio": 0}'
```

Abre `http://localhost:8501` y calcula un riesgo desde la interfaz.

**D4. Evidencias:** rellena `evidencias/EVIDENCIAS.md` con la salida real de
`docker compose ps`, de los `curl` (con y sin clave) y de `scripts/nota.py`, y
guarda una captura del frontend como `evidencias/frontend.png`.

`scripts/nota.py` comprueba el bloque D contra tus contenedores en marcha:
backend en `:8000`, `curl` con clave (200) y sin clave (401), frontend en
`:8501` y conexión del frontend al backend por la red de compose.

## Puntuación

| Bloque | Puntos | Cómo se comprueba |
|---|---:|---|
| A - Proyecto y entorno | 1,5 | `tests/test_a_proyecto.py` |
| B - Datos y preprocesado | 2,5 | `tests/test_b_datos.py` |
| C - Contrato, modelo y API | 3,5 | `tests/test_c_*.py` |
| D - Despliegue | 2,5 | contenedores en marcha + `evidencias/` |

La nota de `scripts/nota.py` es **orientativa**. El profesor revisará además el
código, el `Dockerfile` y las evidencias.

## Orden recomendado

A (10 min) → B (30 min) → C (40 min) → D (30 min) → evidencias (10 min).

El bloque D necesita que funcionen A y B: la imagen instala con el
`pyproject.toml` y el `uv.lock` del bloque A y entrena el modelo con las
funciones del bloque B. Si te atascas en C, puedes desplegar igualmente:
`/health` responderá, aunque `/predict` falle.

## Normas

- No modifiques los tests, `compose.yaml`, `frontend/` ni los ficheros
  marcados como **HECHO**.
- No subas `.venv/`, `models/` ni `.env`.
- Entrega: la carpeta del examen completa con `evidencias/` rellenada.
