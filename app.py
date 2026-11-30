import io
import streamlit as st
from hidraulica import calcular_tramo, exportar_resultados_csv, exportar_resultados_excel

st.set_page_config(page_title="Calculadora Hidráulica", layout="wide")
st.title("Calculadora Hidráulica — Darcy-Weisbach")
st.caption("Agrega tantos tramos como necesites en tiempo real usando `hidraulica.py`.")

# Inicializa la lista de tramos en sesión (crece indefinidamente)
if "tramos" not in st.session_state:
    st.session_state.tramos = [
        {
            "nombre": "Tramo 1",
            "caudal": 0.015346,
            "diametro": 0.1016,
            "longitud": 4.10,
            "rugosidad": 0.0000015,
        }
    ]

col1, col2 = st.columns([1, 1])
with col1:
    if st.button("➕ Agregar nuevo tramo", type="primary"):
        idx = len(st.session_state.tramos) + 1
        st.session_state.tramos.append(
            {
                "nombre": f"Tramo {idx}",
                "caudal": 0.010,
                "diametro": 0.11,
                "longitud": 80.0,
                "rugosidad": 0.0000015,
            }
        )
        st.rerun()

with col2:
    if len(st.session_state.tramos) > 1 and st.button("🗑️ Quitar último tramo"):
        st.session_state.tramos.pop()
        st.rerun()

st.divider()

# Formulario editable por cada tramo
resultados = []
for i, tramo in enumerate(st.session_state.tramos):
    with st.expander(f"Configuración — {tramo['nombre']}", expanded=(i == len(st.session_state.tramos) - 1)):
        c1, c2, c3, c4, c5 = st.columns(5)
        tramo["nombre"] = c1.text_input("Nombre", value=tramo["nombre"], key=f"nom_{i}")
        tramo["caudal"] = c2.number_input("Caudal Q (m³/s)", min_value=0.000001, value=float(tramo["caudal"]), format="%.6f", key=f"q_{i}")
        tramo["diametro"] = c3.number_input("Diámetro D (m)", min_value=0.001, value=float(tramo["diametro"]), format="%.4f", key=f"d_{i}")
        tramo["longitud"] = c4.number_input("Longitud L (m)", min_value=0.01, value=float(tramo["longitud"]), format="%.2f", key=f"l_{i}")
        tramo["rugosidad"] = c5.number_input("Rugosidad k (m)", min_value=0.0000001, value=float(tramo["rugosidad"]), format="%.7f", key=f"k_{i}")

    calc = calcular_tramo(
        caudal=tramo["caudal"],
        diametro=tramo["diametro"],
        longitud=tramo["longitud"],
        rugosidad=tramo["rugosidad"],
    )
    calc["tramo"] = tramo["nombre"]
    calc["longitud_m"] = tramo["longitud"]
    resultados.append(calc)

# Resumen y tabla
st.subheader("Resultados por tramo")
st.dataframe(resultados, width="stretch")

hf_total = sum(r["perdida_carga_hf_m"] for r in resultados)
long_total = sum(r["longitud_m"] for r in resultados)

m1, m2, m3 = st.columns(3)
m1.metric("Tramos calculados", len(resultados))
m2.metric("Longitud total (m)", f"{long_total:.2f}")
m3.metric("Pérdida total ΣHf (m)", f"{hf_total:.4f}")

if resultados:
    b1, b2 = st.columns(2)

    with b1:
        if st.button("💾 Exportar a resultados_tramos.csv"):
            ruta_csv = exportar_resultados_csv(resultados)
            st.success(f"Exportado correctamente en `{ruta_csv}`")

    with b2:
        ruta_xlsx = exportar_resultados_excel(resultados)
        with open(ruta_xlsx, "rb") as archivo_excel:
            datos_excel = archivo_excel.read()

        st.download_button(
            label="📊 Descargar Excel (.xlsx)",
            data=io.BytesIO(datos_excel),
            file_name="resultados_tramos.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )