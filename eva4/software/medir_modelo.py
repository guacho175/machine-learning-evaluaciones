"""Compara cargar el modelo por imagen con mantenerlo en memoria."""
import argparse
import csv
import json
import platform
import sys
from pathlib import Path
from statistics import median
from time import perf_counter

import keras
import tensorflow

from inferencia import CARPETA_MODELO, abrir_imagen, cargar_modelo, clasificar



def ms_desde(inicio):
    return round((perf_counter() - inicio) * 1000, 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrega", type=Path, required=True, help="Carpeta de la entrega académica extraída")
    parser.add_argument("--salida", type=Path, required=True, help="Carpeta para los resultados")
    args = parser.parse_args()
    with (args.entrega / "casos_prueba.csv").open(encoding="utf-8-sig", newline="") as archivo:
        rutas = [args.entrega / fila["archivo"] for fila in csv.DictReader(archivo) if fila["grupo"] == "B"]
    if not rutas:
        raise ValueError("Se necesitan imágenes del grupo B.")
    inicio = perf_counter()
    modelo_cache, clases = cargar_modelo(CARPETA_MODELO)
    carga_inicial = ms_desde(inicio)
    clasificar(modelo_cache, clases, abrir_imagen(rutas[0]))
    pares = []
    for ruta in rutas:
        inicio = perf_counter()
        modelo_nuevo, clases_nuevas = cargar_modelo(CARPETA_MODELO)
        carga = ms_desde(inicio)
        prediccion_nueva, _ = clasificar(modelo_nuevo, clases_nuevas, abrir_imagen(ruta))
        sin_cache = ms_desde(inicio)

        inicio = perf_counter()
        prediccion_cache, _ = clasificar(modelo_cache, clases, abrir_imagen(ruta))
        con_cache = ms_desde(inicio)
        assert [c for c, _ in prediccion_cache] == [c for c, _ in prediccion_nueva]
        assert all(abs(a - b) < 1e-5 for (_, a), (_, b) in zip(prediccion_cache, prediccion_nueva))
        pares.append(dict(archivo=ruta.name, carga_ms=carga, sin_cache_ms=sin_cache, con_cache_ms=con_cache))
        del modelo_nuevo

    sin_cache = median(p["sin_cache_ms"] for p in pares)
    con_cache = median(p["con_cache_ms"] for p in pares)
    resultado = {
        "plataforma": platform.platform(),
        "procesador": platform.processor(),
        "python": sys.version.split()[0],
        "tensorflow": tensorflow.__version__,
        "keras": keras.__version__,
        "modelo_bytes": (CARPETA_MODELO / "modelo.keras").stat().st_size,
        "primera_carga_ms": carga_inicial,
        "mediana_carga_ms": round(median(p["carga_ms"] for p in pares), 2),
        "mediana_sin_cache_ms": round(sin_cache, 2),
        "mediana_con_cache_ms": round(con_cache, 2),
        "reduccion_pct": round((1 - con_cache / sin_cache) * 100, 1),
        "pares": pares,
    }
    evidencia = args.salida
    evidencia.mkdir(parents=True, exist_ok=True)
    (evidencia / "mediciones.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
