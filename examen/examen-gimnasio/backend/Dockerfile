# Imagen del backend (BLOQUE D, TU)
FROM python:3.12-slim
#2 copia y pega del frontend 
# uv copiado desde su imagen oficial
COPY --from=ghcr.io/astral-sh/uv:0.10 /uv /bin/
ENV UV_PYTHON_DOWNLOADS=never

WORKDIR /app

COPY . .

RUN uv sync --frozen --no-dev 

RUN uv run --no-dev python -m gimnasio.modelo

EXPOSE 8000
CMD ["uv", "run", "--no-dev", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
