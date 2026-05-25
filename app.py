import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(layout="wide")

# Crear carpetas si no existen
os.makedirs("uploads", exist_ok=True)
os.makedirs("data", exist_ok=True)

CSV_FILE = "data/presupuestos.csv"

st.title("Sistema de Presupuestos")

# ---------------- FORMULARIO ----------------

with st.form("form_presupuesto"):

    sitio = st.text_input("Sitio")
    rubro = st.text_input("Rubro")
    descripcion = st.text_area("Descripción")

    excel = st.file_uploader(
        "Subir Excel",
        type=["xlsx", "xls"]
    )

    word = st.file_uploader(
        "Subir Word",
        type=["docx"]
    )

    submit = st.form_submit_button("Guardar")

    if submit:

        fecha = datetime.now()

        excel_name = ""
        word_name = ""

        # Guardar Excel
        if excel:

            excel_name = excel.name

            with open(f"uploads/{excel.name}", "wb") as f:
                f.write(excel.getbuffer())

        # Guardar Word
        if word:

            word_name = word.name

            with open(f"uploads/{word.name}", "wb") as f:
                f.write(word.getbuffer())

        nuevo = pd.DataFrame([{
            "fecha": fecha,
            "sitio": sitio,
            "rubro": rubro,
            "descripcion": descripcion,
            "excel": excel_name,
            "word": word_name,
            "estado": "Pendiente"
        }])

        # Guardar CSV
        if os.path.exists(CSV_FILE):

            viejo = pd.read_csv(CSV_FILE)

            df = pd.concat(
                [viejo, nuevo],
                ignore_index=True
            )

        else:

            df = nuevo

        df.to_csv(CSV_FILE, index=False)

        st.success("Presupuesto cargado")

# ---------------- TABLA ----------------

# ---------------- TABLA ----------------

st.subheader("Presupuestos Entrantes")

if os.path.exists(CSV_FILE):

    df = pd.read_csv(CSV_FILE)

    # TABLA GENERAL
    st.dataframe(
    df,
    width="stretch",
    hide_index=True,
    height=(len(df) + 1) * 35
    )

    st.markdown("---")

    # SELECTOR DE PRESUPUESTO
    seleccion = st.selectbox(
        "Seleccionar presupuesto",
        df.index
    )

    row = df.loc[seleccion]

    st.subheader("Detalle del presupuesto")

    st.write(f"📅 Fecha: {row['fecha']}")
    st.write(f"🏢 Sitio: {row['sitio']}")
    st.write(f"🔧 Rubro: {row['rubro']}")
    st.write(f"📝 Descripción: {row['descripcion']}")

    # ESTADO
    nuevo_estado = st.selectbox(
        "Estado",
        [
            "Pendiente",
            "En análisis",
            "Enviado",
            "Aprobado",
            "Rechazado"
        ],
        index=[
            "Pendiente",
            "En análisis",
            "Enviado",
            "Aprobado",
            "Rechazado"
        ].index(row['estado'])
    )

    df.at[seleccion, 'estado'] = nuevo_estado

    # DESCARGAR EXCEL
    if row['excel'] != "":

        excel_path = f"uploads/{row['excel']}"

        if os.path.exists(excel_path):

            with open(excel_path, "rb") as file:

                st.download_button(
                    label=f"⬇ Descargar Excel ({row['excel']})",
                    data=file,
                    file_name=row['excel']
                )

    # DESCARGAR WORD
    if row['word'] != "":

        word_path = f"uploads/{row['word']}"

        if os.path.exists(word_path):

            with open(word_path, "rb") as file:

                st.download_button(
                    label=f"⬇ Descargar Word ({row['word']})",
                    data=file,
                    file_name=row['word']
                )

    # GUARDAR CAMBIOS
    df.to_csv(CSV_FILE, index=False)