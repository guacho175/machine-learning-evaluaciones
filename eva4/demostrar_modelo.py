"""Repite en local una inferencia y emite el registro verificable."""
import argparse
import json
from pathlib import Path

from inferencia import (
    EntradaInvalida, ModeloInvalido, abrir_imagen, cargar_modelo, clasificar,
    evidencia_inferencia, huella_archivo,
)

RAIZ = Path(__file__).resolve().parent.parent / "eva3" / "resultados"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("imagen", type=Path, help="Archivo JPG, PNG o WebP que se probó en la web")
    args = parser.parse_args()
    try:
        imagen = abrir_imagen(args.imagen)
        modelo, clases = cargar_modelo(RAIZ)
        puntajes, tiempo = clasificar(modelo, clases, imagen)
        evidencia = evidencia_inferencia(
            huella_archivo(RAIZ / "modelo.keras"), huella_archivo(args.imagen), puntajes, tiempo
        )
    except (EntradaInvalida, ModeloInvalido, OSError) as error:
        parser.exit(1, f"No se pudo reproducir la inferencia. {error}\n")
    print(json.dumps(evidencia, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
