"""Ejecuta los casos A–E y guarda evidencia reproducible."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from inferencia import CARPETA_MODELO, EntradaInvalida, ModeloInvalido, abrir_imagen, cargar_modelo, clasificar

MINIMO = 0.50
ERRORES = {
    "SIN_IMAGEN": "Selecciona una imagen",
    "ARCHIVO_DANADO": "No se pudo leer la imagen",
    "FORMATO_INVALIDO": "Usa un archivo",
    "MODELO_AUSENTE": "Falta el archivo modelo.keras",
    "CLASES_AUSENTES": "Falta el archivo clases.json",
    "CLASES_DESORDENADAS": "debe conservar el orden",
    "SIN_DETALLE": "No hay detalle visual suficiente",
}


def ejecutar_negativo(caso, entrega):
    tipo = caso["esperado"]
    try:
        if tipo.startswith(("MODELO_", "CLASES_")):
            with TemporaryDirectory() as temporal:
                carpeta = Path(temporal)
                if tipo.startswith("CLASES_"):
                    (carpeta / "modelo.keras").touch()
                if tipo == "CLASES_DESORDENADAS":
                    (carpeta / "clases.json").write_text(
                        '["dragon","centauro","grifo","medusa","minotauro","sirena"]',
                        encoding="utf-8",
                    )
                cargar_modelo(carpeta)
        else:
            abrir_imagen(entrega / caso["archivo"] if caso["archivo"] else None)
    except (EntradaInvalida, ModeloInvalido) as error:
        return str(error), ERRORES[tipo] in str(error)
    return "Se aceptó una entrada inválida", False


def ejecutar(casos, entrega):
    modelo, clases = cargar_modelo(CARPETA_MODELO)
    filas = []
    for caso in casos:
        fila = dict(caso, prediccion="", puntaje="", segunda="", segundo_puntaje="", tiempo_ms="", detalle="")
        if caso["grupo"] == "D":
            fila["detalle"], correcto = ejecutar_negativo(caso, entrega)
        else:
            imagen = abrir_imagen(entrega / caso["archivo"])
            puntajes, ms = clasificar(modelo, clases, imagen)
            fila["prediccion"], fila["puntaje"] = puntajes[0]
            fila["segunda"], fila["segundo_puntaje"] = puntajes[1]
            fila["tiempo_ms"] = round(ms, 2)
            if caso["grupo"] == "E":
                fila["detalle"] = "Objetivo fuera de las seis clases. El modelo sigue devolviendo una categoría."
                correcto = fila["prediccion"] in clases
            else:
                correcto = fila["prediccion"] == caso["esperado"]
                if caso["grupo"] == "A":
                    diferencia = abs(fila["puntaje"] - float(caso["puntaje_referencia_EVA3"]))
                    correcto = correcto and diferencia < 1e-5
        fila["resultado"] = "LIMITACIÓN REGISTRADA" if caso["grupo"] == "E" and correcto else ("OK" if correcto else "FALLO")
        filas.append(fila)
    return filas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minimo", type=float, default=MINIMO, help="Exactitud mínima para B y C, entre 0 y 1")
    parser.add_argument("--entrega", type=Path, required=True, help="Carpeta de la entrega académica extraída")
    parser.add_argument("--salida", type=Path, required=True, help="Carpeta para los resultados")
    args = parser.parse_args()
    if not 0 <= args.minimo <= 1:
        parser.error("--minimo debe estar entre 0 y 1")
    with (args.entrega / "casos_prueba.csv").open(encoding="utf-8-sig", newline="") as archivo:
        casos = list(csv.DictReader(archivo))
    if {caso["grupo"] for caso in casos} != set("ABCDE"):
        raise ValueError("Se necesitan casos de los cinco grupos A–E.")
    for caso in casos:
        if caso["archivo"]:
            huella = sha256((args.entrega / caso["archivo"]).read_bytes()).hexdigest()
            if huella != caso["sha256"]:
                raise ValueError(f"El archivo del caso {caso['id']} no coincide con el manifiesto de pruebas.")
    filas = ejecutar(casos, args.entrega)
    nuevas = [fila for fila in filas if fila["grupo"] in ("B", "C")]
    if len(nuevas) < 10 or len({fila["archivo"] for fila in nuevas}) != len(nuevas):
        raise ValueError("Se necesitan al menos diez archivos nuevos distintos.")
    aciertos = sum(fila["resultado"] == "OK" for fila in nuevas)
    exactitud = aciertos / len(nuevas)
    fallas_tecnicas = [fila["id"] for fila in filas if fila["grupo"] in ("A", "D", "E") and fila["resultado"] == "FALLO"]
    evidencia = args.salida
    evidencia.mkdir(parents=True, exist_ok=True)
    with (evidencia / "resultados_pruebas.csv").open("w", encoding="utf-8-sig", newline="") as archivo:
        salida = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        salida.writeheader()
        salida.writerows(filas)
    resumen = dict(aciertos=aciertos, nuevas=len(nuevas), exactitud=exactitud, minimo=args.minimo,
                   fallas_tecnicas=fallas_tecnicas, total_casos=len(filas))
    (evidencia / "resumen_pruebas.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    for fila in filas:
        detalle = fila["detalle"] or f'{fila["prediccion"]} ({fila["puntaje"]:.2%})'
        print(f'{fila["id"]}  {fila["resultado"]:<21} {detalle}')
    print(f"Exactitud B–C {aciertos}/{len(nuevas)} = {exactitud:.1%}. Mínimo predefinido: {args.minimo:.0%}.")
    return int(bool(fallas_tecnicas) or exactitud < args.minimo)


if __name__ == "__main__":
    raise SystemExit(main())
