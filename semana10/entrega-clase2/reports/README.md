# S10.7 Informe de carga

Hice una prueba de carga de 1 minuto con 20 usuarios simulados contra la API en local, usando la clave del cliente `front`. Los números son de mi portátil.

## Cómo lo medí

| Dato | Valor |
| --- | --- |
| Comando de la API | `uv run fastapi dev` (1 proceso) |
| Comando de Locust | `uv run --group load locust -f locustfile.py --headless -u 20 -r 5 -t 1m --host http://127.0.0.1:8000 --csv reports/s10` |
| Cliente usado | `front` |
| `rate_limit_per_minute` del cliente | 60 |
| Máquina | MacBook Air con chip Apple M5 y macOS Tahoe |

Locust ha dejado en esta carpeta `s10_stats.csv`, `s10_failures.csv`, `s10_stats_history.csv` y `s10_exceptions.csv`. Las capturas de /docs están en `capturas/`.

## Resultados

Los datos salen de `s10_stats.csv`.

| Endpoint | Peticiones | RPS | p50 (ms) | p95 (ms) | Fallos | % 429 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `POST /v1/predictions` | 704 | 12.31 | 5 | 8 | 652 | 92.6 % |
| `/v1/predictions [422]` | 94 | 1.64 | 5 | 10 | 86 | - |
| `GET /health` | 102 | 1.78 | 4 | 6 | 0 | - |
| Aggregated | 900 | 15.74 | 5 | 8 | 738 | 82.0 % |

El % 429 es fallos 429 entre peticiones de esa fila. En Aggregated lo divido entre todas las de la prueba.

## Análisis

- `front` tiene un límite de 60 peticiones por minuto y en la prueba pasaron justo 60, 52 predicciones y 8 con datos inválidos, que también cuentan. Locust pidió 798 entre las dos filas de predicciones y 798 menos 60 son los 738 fallos. Por eso sale ese 92.6 % de 429 en predicciones.
- La fila `[422]` sale casi toda como fallo pero no es un problema de validación. Cuando se acaba la cuota la API contesta 429 antes de mirar el cuerpo y Locust esperaba un 422.
- `GET /health` tiene p50 de 4 ms y p95 de 6 ms, y `POST /v1/predictions` p50 de 5 ms y p95 de 8 ms. Se parecen porque casi todos los POST son 429, que se contestan muy rápido. Esa latencia no dice cuánto tarda de verdad una predicción.
- Con dos workers cada proceso tendría su propio contador en memoria. Cada uno dejaría pasar 60 por minuto y un cliente podría hacer hasta 120, así que el límite no se cumpliría. Habría que guardar el contador en algo compartido como Redis o poner el límite en un gateway.
- Para medir lo que aguanta el servicio y no la cuota probaría con un cliente con un límite muy alto en el `.env`, por ejemplo 100000 por minuto. Así casi no habría 429 y se vería la latencia y las peticiones por segundo reales.
