# Evidencias del despliegue

Pega debajo de cada apartado la salida **real** de tu terminal (Git Bash).

## 1. Contenedores en marcha

```bash
docker compose ps
```

```
(pega aquí la salida):

albertorey@MacBook-Air-de-Alberto examen-gimnasio % docker compose ps
NAME                         IMAGE                      COMMAND                  SERVICE    CREATED         STATUS         PORTS
examen-gimnasio-backend-1    examen-gimnasio-backend    "uv run --no-dev uvi…"   backend    2 minutes ago   Up 2 minutes   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
examen-gimnasio-frontend-1   examen-gimnasio-frontend   "uv run --no-dev str…"   frontend   2 minutes ago   Up 2 minutes   0.0.0.0:8501->8501/tcp, [::]:8501->8501/tcp
```

## 2. Backend vivo

```bash
curl -s http://localhost:8000/health
```

```
(pega aquí la salida)
albertorey@MacBook-Air-de-Alberto examen-gimnasio % curl -s http://localhost:8000/health
{"status":"ok"}% 
```

## 3. Predicción desde otra terminal, con la clave

```bash
curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -H "X-API-Key: <TU_CLAVE>" \
  -d '{"edad": 35, "meses_antiguedad": 12, "visitas_mes": 6, "plan": "estandar", "cuota_mensual": 42.0, "entrenador_personal": "no", "quejas_ultimo_anio": 0}'
```

```
(pega aquí la salida)

albertorey@MacBook-Air-de-Alberto examen-gimnasio % curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -H "X-API-Key: mi-api-key" \
  -d '{"edad": 35, "meses_antiguedad": 12, "visitas_mes": 6, "plan": "estandar", "cuota_mensual": 42.0, "entrenador_personal": "no", "quejas_ultimo_anio": 0}'
{"probabilidad_baja":0.6054,"riesgo":"alto","version_modelo":"1.0.0"}% 
```

## 4. La misma petición sin clave

```bash
curl -s -i -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{"edad": 35}'
```

```
(pega aquí la salida: debe ser 401)

albertorey@MacBook-Air-de-Alberto examen-gimnasio % curl -s -i -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{"edad": 35}'
HTTP/1.1 401 Unauthorized
date: Wed, 09 Dec 2026 18:07:03 GMT
server: uvicorn
content-length: 60
content-type: application/json

{"detail":"La api key recibida no es la esperada,revisarlo"}%  
```

## 5. Frontend conectado

Captura de `http://localhost:8501` con una predicción. Guárdala en esta carpeta
como `frontend.png`.

La he guardado dentro de examen-gimnasio tambien:
![alt text](frontend.png)
## 6. Nota orientativa

```bash
uv run --no-project python scripts/nota.py
```

```
(pega aquí la tabla final)
albertorey@MacBook-Air-de-Alberto examen-gimnasio % uv run --no-project python scripts/nota.py
Ejecutando tests del backend...

Bloque                          Tests       Puntos
A - Proyecto y entorno           5/5      1.50 / 1.5
B - Datos y preprocesado        13/13     2.50 / 2.5
C - Contrato, modelo y API      33/33     3.50 / 3.5

D - Despliegue con Docker Compose
  [x] Backend en contenedor responde en :8000/health (0.75)
  [x] POST /predict: 200 con la clave de .env y 401 sin ella (0.75)
  [x] Frontend en contenedor responde en :8501 (0.5)
  [x] El frontend llega al backend por la red de compose (0.5)
D - Despliegue                            2.50 / 2.5

NOTA ORIENTATIVA                          10.00 / 10
```
