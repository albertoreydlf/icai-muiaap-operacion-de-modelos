"""Frontend Streamlit (HECHO, no tocar)."""
import streamlit as st

import cliente_api

COLORES = {"bajo": "green", "medio": "orange", "alto": "red"}

st.set_page_config(page_title="Riesgo de baja", page_icon="🏋️")
st.title("🏋️ ¿Se dará de baja este socio?")
st.caption(f"Datos sintéticos · Examen de Operación de Modelos · API: {cliente_api.API_URL}")

with st.form("socio"):
    col1, col2 = st.columns(2)
    edad = col1.number_input("Edad", min_value=0, max_value=120, value=35)
    meses = col2.number_input("Meses de antigüedad", min_value=0, max_value=500, value=12)
    visitas = col1.number_input("Visitas en el último mes", min_value=0, max_value=100, value=6)
    quejas = col2.number_input("Quejas en el último año", min_value=0, max_value=50, value=0)
    plan = col1.selectbox("Plan", ["basico", "estandar", "premium"])
    cuota = col2.number_input("Cuota mensual (€)", min_value=0.0, max_value=1000.0, value=25.0)
    entrenador = col1.selectbox("Entrenador personal", ["no", "si"])
    enviado = st.form_submit_button("Calcular riesgo", type="primary")

if enviado:
    valores = {
        "edad": edad,
        "meses_antiguedad": meses,
        "visitas_mes": visitas,
        "plan": plan,
        "cuota_mensual": cuota,
        "entrenador_personal": entrenador,
        "quejas_ultimo_anio": quejas,
    }
    with st.spinner("Consultando la API..."):
        respuesta = cliente_api.consultar(valores)

    if respuesta["ok"]:
        prediccion = respuesta["prediccion"]
        st.metric("Probabilidad de baja", f"{prediccion['probabilidad_baja']:.0%}")
        st.markdown(f"Riesgo: :{COLORES[prediccion['riesgo']]}[**{prediccion['riesgo'].upper()}**]")
        st.caption(f"Modelo {prediccion['version_modelo']}")
    else:
        st.error("No se ha podido calcular el riesgo:")
        for mensaje in respuesta["errores"]:
            st.markdown(f"- {mensaje}")
