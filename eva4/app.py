"""Aplicación web de inferencia de la Evaluación 4."""
import json
import logging
from hashlib import sha256
from pathlib import Path

import streamlit as st

from inferencia import (
    CLASES, NOMBRES, EntradaInvalida, ModeloInvalido, abrir_imagen, cargar_modelo,
    clasificar, evidencia_inferencia, huella_archivo,
)

RAIZ = Path(__file__).resolve().parent.parent / "eva3" / "resultados"

st.set_page_config(page_title="Bestiario | Clasificador", page_icon="🐉", layout="centered")
st.markdown(
    """
    <style>
    .block-container { max-width: 66rem; padding-top: 3.8rem; }
    [data-testid="stMarkdownContainer"] h1, [data-testid="stMarkdownContainer"] h2, [data-testid="stMarkdownContainer"] h3, .resultado { font-family: Georgia, serif; }
    [data-testid="stMarkdownContainer"] h1 { font-size: clamp(2.65rem, 7vw, 4.5rem); letter-spacing: -0.055em; line-height: 1.02; }
    .catalogo { color:#255a53; margin:0 0 .55rem; font-size:.75rem; font-weight:700; letter-spacing:.14em; text-transform:uppercase; }
    .clases { display:flex; flex-wrap:wrap; gap:.4rem .5rem; margin:.9rem 0 1.35rem; padding:0; list-style:none; }
    .clases li { border:1px solid #c7d7cc; background:#f1f5ec; border-radius:4px; padding:.24rem .62rem; color:#263c37; font-size:.87rem; }
    [data-testid="stFileUploaderDropzone"] { border:1px dashed #739b86; border-radius:8px; }
    [data-testid="stMarkdownContainer"] p.resultado { color:#1c493e; font-size:clamp(1.9rem, 4vw, 2.8rem); line-height:1.1; margin:.15rem 0 .6rem; }
    [data-testid="stAppDeployButton"] { display:none; }
    @media(max-width:600px){ .block-container { padding-top:2.7rem; } }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource(show_spinner=False)
def modelo_en_memoria():
    modelo, clases = cargar_modelo(RAIZ)
    return modelo, clases, huella_archivo(RAIZ / 'modelo.keras')


st.markdown('<p class="catalogo">Banco de recursos didácticos</p>', unsafe_allow_html=True)
st.title("Bestiario mitológico")
st.write("Sube una ilustración para sugerir su categoría en el catálogo.")
st.markdown(
    '<ul class="clases" aria-label="Categorías del modelo">'
    + "".join(f"<li>{NOMBRES[clase]}</li>" for clase in CLASES)
    + "</ul>",
    unsafe_allow_html=True,
)

archivo = st.file_uploader(
    "Selecciona una imagen",
    type=["jpg", "jpeg", "png", "webp"],
    max_upload_size=20,
    help="JPG, PNG o WebP. Hasta 20 MB y 24 megapíxeles.",
)
if archivo is None:
    st.info("Selecciona una imagen para empezar.")
    st.stop()

try:
    imagen = abrir_imagen(archivo)
    with st.spinner("Clasificando la imagen…"):
        modelo, clases, huella_modelo = modelo_en_memoria()
        puntajes, tiempo = clasificar(modelo, clases, imagen)
except (EntradaInvalida, ModeloInvalido) as error:
    st.error(str(error))
    st.stop()
except Exception:
    logging.getLogger(__name__).exception("Error de inferencia")
    st.error("No pudimos generar una predicción para esta imagen. Prueba otra.")
    st.stop()

clase, puntaje = puntajes[0]
vista, resultado = st.columns(2, gap="large")
with vista:
    st.subheader("Imagen recibida")
    st.image(imagen, caption=archivo.name, width="stretch")

with resultado:
    st.subheader("Sugerencia del modelo")
    st.markdown(f'<p class="resultado">{NOMBRES[clase]}</p>', unsafe_allow_html=True)
    st.text(f"Puntaje principal · {puntaje:.2%}")
    st.caption("Los puntajes comparan solo las seis criaturas. Si la imagen muestra algo distinto, descarta la sugerencia.")
    st.caption(f"Preparación e inferencia · {tiempo:.0f} ms")
    if puntaje < 0.60 or puntaje - puntajes[1][1] < 0.10:
        st.warning("Resultado ambiguo. Revisa la etiqueta antes de usarla.")
    st.markdown("**Puntajes por clase**")
    for etiqueta, valor in puntajes:
        st.progress(valor, text=f"{NOMBRES[etiqueta]} · {valor:.2%}")


with st.expander("Ver evidencia de ejecución"):
    st.caption("Compara las huellas y los puntajes con una ejecución independiente sobre la misma imagen.")
    registro = evidencia_inferencia(huella_modelo, sha256(archivo.getbuffer()).hexdigest(), puntajes, tiempo)
    contenido = json.dumps(registro, ensure_ascii=False, indent=2)
    st.code(contenido, language="json")
    st.download_button("Descargar evidencia JSON", contenido, file_name="evidencia_inferencia.json",
                       mime="application/json", on_click="ignore")
