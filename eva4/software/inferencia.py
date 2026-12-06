"""Inferencia y validación compartidas por la web y las pruebas."""
import json
import logging
from datetime import datetime, timezone
from hashlib import file_digest
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

CARPETA_MODELO = Path(__file__).resolve().parents[2] / "eva3" / "resultados"
CLASES = ("centauro", "dragon", "grifo", "medusa", "minotauro", "sirena")
NOMBRES = {
    "centauro": "Centauro",
    "dragon": "Dragón occidental alado",
    "grifo": "Grifo",
    "medusa": "Medusa",
    "minotauro": "Minotauro",
    "sirena": "Sirena de cola de pez",
}
FORMATOS = ("JPEG", "PNG", "WEBP")
TAMANO = (96, 96)
MAX_PIXELES = 24_000_000


class EntradaInvalida(ValueError):
    """La imagen seleccionada no cumple el contrato de entrada."""


class ModeloInvalido(RuntimeError):
    """El modelo o la configuración no están disponibles para inferencia."""


def abrir_imagen(archivo):
    if archivo is None:
        raise EntradaInvalida("Selecciona una imagen para empezar.")
    try:
        with Image.open(archivo) as original:
            if original.format not in FORMATOS:
                raise EntradaInvalida("Usa un archivo JPG, PNG o WebP.")
            if original.width * original.height > MAX_PIXELES:
                raise EntradaInvalida("La imagen supera 24 megapíxeles. Prueba con una versión más pequeña.")
            imagen = ImageOps.exif_transpose(original).convert("RGB")
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError) as error:
        raise EntradaInvalida("No se pudo leer la imagen. Comprueba que el archivo esté completo.") from error
    muestra = np.asarray(ImageOps.contain(imagen.convert("L"), TAMANO))
    sombra, luz = np.percentile(muestra, (1, 99))
    if luz - sombra <= 4 or (luz <= 14 and luz - sombra <= 9):
        raise EntradaInvalida("No hay detalle visual suficiente. Sube una ilustración con el sujeto visible.")
    return imagen


def cargar_modelo(carpeta):
    carpeta = Path(carpeta)
    modelo_path = carpeta / "modelo.keras"
    clases_path = carpeta / "clases.json"
    if not modelo_path.is_file():
        raise ModeloInvalido("Falta el archivo modelo.keras.")
    if not clases_path.is_file():
        raise ModeloInvalido("Falta el archivo clases.json.")
    try:
        clases = json.loads(clases_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ModeloInvalido("No se pudo leer el archivo clases.json.") from error
    if not isinstance(clases, list) or tuple(clases) != CLASES:
        raise ModeloInvalido("El archivo clases.json debe conservar el orden de la EVA 3.")
    try:
        import keras

        modelo = keras.models.load_model(modelo_path, compile=False)
    except Exception as error:
        logging.getLogger(__name__).exception("Error al cargar modelo.keras")
        raise ModeloInvalido("No se pudo cargar el modelo. Revisa el archivo y las dependencias.") from error
    if modelo.input_shape != (None, *TAMANO, 3) or modelo.output_shape != (None, len(clases)):
        raise ModeloInvalido("El modelo no coincide con el tamaño de entrada o las clases de la EVA 3.")
    return modelo, clases


def clasificar(modelo, clases, imagen):
    inicio = perf_counter()
    entrada = np.asarray(ImageOps.pad(imagen, TAMANO, color=(255, 255, 255)))
    # La primera capa del clasificador lleva los píxeles a [-1, 1].
    probabilidades = modelo([entrada[None]], training=False).numpy()[0]
    if not np.isfinite(probabilidades).all() or not np.isclose(probabilidades.sum(), 1, atol=1e-5):
        raise ModeloInvalido("El modelo devolvió puntajes inválidos.")
    orden = np.argsort(-probabilidades, kind="stable")
    puntajes = [(clases[i], float(probabilidades[i])) for i in orden]
    return puntajes, (perf_counter() - inicio) * 1_000


def huella_archivo(ruta):
    with Path(ruta).open("rb") as archivo:
        return file_digest(archivo, "sha256").hexdigest()


def evidencia_inferencia(huella_modelo, huella_imagen, puntajes, tiempo):
    return {
        "modelo": "modelo.keras",
        "sha256_modelo": huella_modelo,
        "sha256_imagen": huella_imagen,
        "forma_entrada": [1, *TAMANO, 3],
        "inferida_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "preparacion_e_inferencia_ms": round(tiempo, 2),
        "puntajes": dict(puntajes),
    }
