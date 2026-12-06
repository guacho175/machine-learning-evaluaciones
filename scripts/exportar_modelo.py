"""Convierte el clasificador Keras de EVA 3 a ONNX para la demo."""
import argparse
from pathlib import Path

import onnx
import tensorflow as tf
import tf2onnx


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origen", type=Path)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    modelo = tf.keras.models.load_model(args.origen, compile=False)
    if modelo.input_shape != (None, 96, 96, 3) or modelo.output_shape != (None, 6):
        parser.error("El modelo debe aceptar RGB de 96 × 96 y devolver seis puntajes.")

    firma = [tf.TensorSpec([1, 96, 96, 3], tf.float32, name="imagen")]

    @tf.function(input_signature=firma, autograph=False)
    def inferir(imagen):
        return modelo(imagen, training=False)

    args.destino.parent.mkdir(parents=True, exist_ok=True)
    tf2onnx.convert.from_function(
        inferir, input_signature=firma, opset=17, output_path=str(args.destino)
    )
    onnx.checker.check_model(str(args.destino))


if __name__ == "__main__":
    main()
