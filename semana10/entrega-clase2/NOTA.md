# Nota de la semana 10

He subido la API a la versión 2.0.0 porque ahora para predecir hay que mandar la cabecera X-API-Key. Antes cualquiera podía llamar a /v1/predictions y ahora esa misma llamada da un 401, así que los clientes que ya existían dejan de funcionar si no cambian nada. Por eso lo he tratado como un cambio grande de versión y no como uno pequeño.

El front de Streamlit de la semana 7 tiene que cambiar para seguir funcionando. Tiene que mandar X-API-Key en cada petición y saber qué hacer con las respuestas nuevas. Un 401 quiere decir que falta la clave o está mal, un 403 que la clave no tiene permiso y un 429 que se ha pasado del límite, así que debe esperar los segundos de la cabecera Retry-After antes de volver a intentarlo.

La clave del front la guardaría en una variable de entorno o en un .env que no se sube a git. No la pondría nunca en el código. En el repo solo está el .env.example con claves de ejemplo que empiezan por cambia-.
