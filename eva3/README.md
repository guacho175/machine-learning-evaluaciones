# EVA 3 · Entrenamiento y clasificador de escritorio

El clasificador propone una categoría para ilustraciones de un banco didáctico. El modelo MobileNetV2 obtuvo 61 aciertos sobre 76 imágenes reservadas y F1 macro de 0,797 en la evaluación académica.

## Abrir la interfaz original

En Windows con Python 3.12 de 64 bits, ejecuta `Abrir_Evaluacion.cmd`. La primera ejecución instala las dependencias. La ventana `software/demostracion.pyw` carga el modelo de `resultados/`. Puedes probar el centauro sintético incluido o abrir otra imagen. También puedes usar la [demo web](https://guacho175.github.io/machine-learning-evaluaciones/).

## Entrenamiento y exportación

El [notebook](software/entrenamiento_cnn.ipynb) documenta la separación de familias visuales, el entrenamiento y el ajuste fino. Para repetir el entrenamiento se necesita el corpus académico original bajo `dataset/`, con su manifiesto y particiones. Para inferencia basta el modelo incluido.

La exportación se probó con TensorFlow 2.21.0, Keras 3.15.1, tf2onnx 1.17.0 y ONNX 1.23.2. Con esas dependencias instaladas en Python 3.12, ejecuta desde la raíz del repositorio:

```sh
python scripts/exportar_modelo.py eva3/resultados/modelo.keras docs/modelo/bestiario.onnx
```
