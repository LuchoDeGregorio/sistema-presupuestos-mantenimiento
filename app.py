import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(layout="wide")

# ---------------- CONFIGURACION ----------------

#os.makedirs("presupuestos", exist_ok=True)
DESKTOP = os.path.join(
    os.path.expanduser("~"),
    "Desktop"
)

PRESUPUESTOS_DIR = os.path.join(
    DESKTOP,
    "Presupuestos"
)

os.makedirs(
    PRESUPUESTOS_DIR,
    exist_ok=True
)

os.makedirs("uploads", exist_ok=True)
os.makedirs("data", exist_ok=True)

EXCEL_FILE = "data/presupuestos.xlsx"

if not os.path.exists(EXCEL_FILE):

    df_vacio = pd.DataFrame(columns=[

        "id_interno",
        "id_v10",
        "fecha_ingreso",

        "sitio",
        "detalle",

        "estado",
        "version",

        "empresa",

        "costo",
        "venta",
        "venta_redeterminada",

        "mail_origen",

        "archivos",

        "fecha_envio",
        "fecha_cierre",

        "ruta_carpeta",

        "fecha_ultima_modificacion"

    ])

    df_vacio.to_excel(
        EXCEL_FILE,
        index=False
    )

# ---------------- TITULO ----------------

st.title("Sistema de Gestión de Presupuestos")

# ---------------- FORMULARIO ----------------

with st.form("form_presupuesto"):

    sitio = st.text_input("Sitio")

    detalle = st.text_area("Detalle")

    archivos = st.file_uploader(
        "Adjuntar archivos",
        accept_multiple_files=True
    )

    submit = st.form_submit_button("Guardar")

    if submit:

        fecha = datetime.now()

        nombre_carpeta = (
            "TEMP_" +
            fecha.strftime("%Y%m%d_%H%M%S")
        )

       # ruta_carpeta = os.path.join(
       #     "presupuestos",
       #     nombre_carpeta
       # )
        
        ruta_carpeta = os.path.join(
        PRESUPUESTOS_DIR,
        nombre_carpeta
        )

        os.makedirs(
            ruta_carpeta,
            exist_ok=True
        )

        archivos_guardados = []
        

        if archivos:

            for archivo in archivos:
                
                ruta = os.path.join(
                    ruta_carpeta,
                    archivo.name
                )

                with open(ruta, "wb") as f:

                    f.write(archivo.getbuffer())

                archivos_guardados.append(
                    archivo.name
                )

        nuevo = pd.DataFrame([{

            "id_interno": "",
            "id_v10": "",

            "fecha_ingreso": fecha,

            "sitio": sitio,
            "detalle": detalle,

            "estado": "Pendiente",
            "version": 1,

            "empresa": "",

            "costo": "",
            "venta": "",
            "venta_redeterminada": "",

            "mail_origen": "",

            "archivos": ";".join(archivos_guardados),

            "fecha_envio": "",
            "fecha_cierre": "",

            "ruta_carpeta": ruta_carpeta,

            "fecha_ultima_modificacion": fecha

        }])

        viejo = pd.read_excel(EXCEL_FILE)

        df = pd.concat(
            [viejo, nuevo],
            ignore_index=True
        )

        df.to_excel(
            EXCEL_FILE,
            index=False
        )

        st.success("Presupuesto cargado")

# ---------------- CARGAR DATOS ----------------

df = pd.read_excel(EXCEL_FILE)

# ---------------- INDICADORES ----------------

pendientes = len(
    df[df["estado"] == "Pendiente"]
)

devueltos = len(
    df[df["estado"] == "Devuelto al Sitio"]
)

cerrados = len(
    df[df["estado"] == "Cerrado"]
)

total = len(df)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Pendientes", pendientes)
col2.metric("Devueltos", devueltos)
col3.metric("Cerrados", cerrados)
col4.metric("Total", total)

st.markdown("---")

# ---------------- FILTRO ----------------

filtro_estado = st.selectbox(
    "Filtrar por estado",
    [
        "Todos",
        "Pendiente",
        "En Proceso",
        "Devuelto al Sitio",
        "Enviado al Cliente",
        "Observado por Cliente",
        "Cerrado"
    ]
)

df_filtrado = df.copy()

if filtro_estado != "Todos":

    df_filtrado = df_filtrado[
        df_filtrado["estado"] == filtro_estado
    ]

# ---------------- TABLA ----------------

st.subheader("Presupuestos")

tabla_resumen = df_filtrado[
    [
        "id_v10",
        "fecha_ingreso",
        "sitio",
        "detalle",
        "costo",
        "venta",
        "version",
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

    st.write(f"📅 Fecha: {row['fecha_ingreso']}")
    st.write(f"🏢 Sitio: {row['sitio']}")
    st.write(f"📝 Detalle: {row['detalle']}")
    st.write(f"🔢 ID V10: {row['id_v10']}")
    st.write(f"🔄 Versión: V{row['version']}")
    st.write(f"📁 Carpeta: {row['ruta_carpeta']}")

    estados = [
        "Pendiente",
        "En Proceso",
        "Devuelto al Sitio",
        "Enviado al Cliente",
        "Observado por Cliente",
        "Cerrado"
    ]

    estado_actual = row["estado"]

    if estado_actual not in estados:
        estado_actual = "Pendiente"

    nuevo_estado = st.selectbox(
        "Estado",
        estados,
        index=estados.index(estado_actual)
    )

    if nuevo_estado != row["estado"]:

        df.at[seleccion, "estado"] = nuevo_estado
        df.at[
            seleccion,
            "fecha_ultima_modificacion"
        ] = datetime.now()

        df.to_excel(
            EXCEL_FILE,
            index=False
        )

    st.markdown("---")

    st.subheader("Archivos asociados")

    if pd.notna(row["archivos"]):

        lista_archivos = str(
            row["archivos"]
        ).split(";")

        for archivo in lista_archivos:

            if archivo.strip() != "":

                st.write(f"📄 {archivo}")