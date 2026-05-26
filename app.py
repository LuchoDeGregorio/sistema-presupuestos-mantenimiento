import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(layout="wide")

# ---------------- CONFIGURACION ----------------

# Crear carpetas si no existen
os.makedirs("uploads", exist_ok=True)
os.makedirs("data", exist_ok=True)

CSV_FILE = "data/presupuestos.csv"

# Crear CSV vacío si no existe
if not os.path.exists(CSV_FILE):

    df_vacio = pd.DataFrame(
        columns=[
            "fecha",
            "sitio",
            "rubro",
            "descripcion",

            "excel_complementario",
            "excel_costo",

            "word",

            "pdf_presupuesto",
            "pdf_informe",

            "estado"
        ]
    )

    df_vacio.to_csv(CSV_FILE, index=False)

# ---------------- TITULO ----------------

st.title("Sistema de Presupuestos")

# ---------------- FORMULARIO ----------------

with st.form("form_presupuesto"):

    sitio = st.text_input("Sitio")

    rubro = st.text_input("Rubro")

    descripcion = st.text_area("Descripción")

    excel_complementario = st.file_uploader(
    "Subir Complementario",
    type=["xlsx", "xls"]
    )

    excel_costo = st.file_uploader(
    "Subir Costo",
    type=["xlsx", "xls"]
    )

    word = st.file_uploader(
        "Subir carta comercial",
        type=["docx"]
    )
    
    pdf_presupuesto = st.file_uploader(
    "Subir Presupuesto PDF",
    type=["pdf"]
    )

    pdf_informe = st.file_uploader(
        "Subir Informe Técnico PDF",
        type=["pdf"]
    )

    submit = st.form_submit_button("Guardar")

    if submit:

        fecha = datetime.now()

        complementario_name = ""
        costo_name = ""
        word_name = ""
        pdf_presupuesto_name = ""
        pdf_informe_name = ""

        # ---------------- GUARDAR COMPLEMENTARIO ----------------

        if excel_complementario:

            complementario_name = excel_complementario.name

            with open(
                f"uploads/{excel_complementario.name}",
                "wb"
            ) as f:

                f.write(excel_complementario.getbuffer())

        # ---------------- GUARDAR COSTO ----------------

        if excel_costo:

            costo_name = excel_costo.name

            with open(
                f"uploads/{excel_costo.name}",
                "wb"
            ) as f:

                f.write(excel_costo.getbuffer())

        # ---------------- GUARDAR WORD ----------------

        if word:

            word_name = word.name

            with open(
                f"uploads/{word.name}",
                "wb"
            ) as f:

                f.write(word.getbuffer())
                
        # ---------------- GUARDAR PRESUPUESTO PDF ----------------

        if pdf_presupuesto:

            pdf_presupuesto_name = pdf_presupuesto.name

            with open(
                f"uploads/{pdf_presupuesto.name}",
                "wb"
            ) as f:

                f.write(pdf_presupuesto.getbuffer())

        # ---------------- GUARDAR INFORME PDF ----------------

        if pdf_informe:

            pdf_informe_name = pdf_informe.name

            with open(
                f"uploads/{pdf_informe.name}",
                "wb"
            ) as f:

                f.write(pdf_informe.getbuffer())

        # ---------------- NUEVO REGISTRO ----------------
        nuevo = pd.DataFrame([{

            "fecha": fecha,
            "sitio": sitio,
            "rubro": rubro,
            "descripcion": descripcion,

            "excel_complementario": complementario_name,
            "excel_costo": costo_name,

            "word": word_name,

            "pdf_presupuesto": pdf_presupuesto_name,
            "pdf_informe": pdf_informe_name,

            "estado": "Pendiente"

        }])
        

        viejo = pd.read_csv(CSV_FILE)

        df = pd.concat(
            [viejo, nuevo],
            ignore_index=True
        )

        df.to_csv(CSV_FILE, index=False)

        st.success("Presupuesto cargado")

# ---------------- PRESUPUESTOS ----------------

st.subheader("Presupuestos Entrantes")

df = pd.read_csv(CSV_FILE)

# ---------------- INDICADORES ----------------

pendientes = len(df[df["estado"] == "Pendiente"])

correcciones = len(
    df[df["estado"] == "Corrección solicitada"]
)

procesados = len(df[df["estado"] == "Procesado"])

total = len(df)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Pendientes", pendientes)
col2.metric("Correcciones", correcciones)
col3.metric("Procesados", procesados)
col4.metric("Total", total)

st.markdown("---")

# ---------------- FILTRO ----------------

filtro_estado = st.selectbox(
    "Filtrar por estado",
    [
        "Todos",
        "Pendiente",
        "Corrección solicitada",
        "Procesado"
    ]
)

df_filtrado = df.copy()

if filtro_estado != "Todos":

    df_filtrado = df_filtrado[
        df_filtrado["estado"] == filtro_estado
    ]

# ---------------- TABLA ----------------

tabla_resumen = df_filtrado[
    [
        "fecha",
        "sitio",
        "rubro",
        "estado"
    ]
]

st.dataframe(
    tabla_resumen,
    width="stretch",
    hide_index=True,
    height=(len(tabla_resumen) + 1) * 35
)

st.markdown("---")

# ---------------- DETALLE ----------------

if len(df_filtrado) > 0:

    seleccion = st.selectbox(
        "Seleccionar presupuesto",
        df_filtrado.index
    )

    row = df.loc[seleccion]

    st.subheader("Detalle del presupuesto")

    st.write(f"📅 Fecha: {row['fecha']}")
    st.write(f"🏢 Sitio: {row['sitio']}")
    st.write(f"🔧 Rubro: {row['rubro']}")
    st.write(f"📝 Descripción: {row['descripcion']}")

    # ---------------- ESTADO ----------------

    estados = [
        "Pendiente",
        "Corrección solicitada",
        "Procesado"
    ]

    nuevo_estado = st.selectbox(
        "Estado",
        estados,
        index=estados.index(row['estado'])
    )

    df.at[seleccion, 'estado'] = nuevo_estado

    # ---------------- DESCARGAS ----------------

# ---------------- DESCARGAR COMPLEMENTARIO ----------------

    if row['excel_complementario'] != "":

        archivo_path = f"uploads/{row['excel_complementario']}"

        if os.path.exists(archivo_path):

            with open(archivo_path, "rb") as file:

                st.download_button(
                    label="⬇ Descargar Complementario",
                    data=file,
                    file_name=row['excel_complementario']
                )

    # ---------------- DESCARGAR COSTO ----------------

    if row['excel_costo'] != "":

        archivo_path = f"uploads/{row['excel_costo']}"

        if os.path.exists(archivo_path):

            with open(archivo_path, "rb") as file:

                st.download_button(
                    label="⬇ Descargar Costo",
                    data=file,
                    file_name=row['excel_costo']
                )

    # ---------------- DESCARGAR WORD ----------------

    if row['word'] != "":

        archivo_path = f"uploads/{row['word']}"

        if os.path.exists(archivo_path):

            with open(archivo_path, "rb") as file:

                st.download_button(
                    label="⬇ Descargar Carta Comercial",
                    data=file,
                    file_name=row['word']
                )

    # ---------------- DESCARGAR PRESUPUESTO PDF ----------------

    if row['pdf_presupuesto'] != "":

        archivo_path = f"uploads/{row['pdf_presupuesto']}"

        if os.path.exists(archivo_path):

            with open(archivo_path, "rb") as file:

                st.download_button(
                    label="⬇ Descargar Presupuesto PDF",
                    data=file,
                    file_name=row['pdf_presupuesto']
                )

    # ---------------- DESCARGAR INFORME PDF ----------------

    if row['pdf_informe'] != "":

        archivo_path = f"uploads/{row['pdf_informe']}"

        if os.path.exists(archivo_path):

            with open(archivo_path, "rb") as file:

                st.download_button(
                    label="⬇ Descargar Informe Técnico",
                    data=file,
                    file_name=row['pdf_informe']
                )
    # ---------------- GUARDAR ----------------git status
    df.to_csv(CSV_FILE, index=False)