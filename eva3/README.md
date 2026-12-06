# EVA 3 · Entrenamiento y clasificación

Esta etapa transforma las etiquetas de la [EVA 2](../eva2/) en un modelo de clasificación de seis criaturas. El [notebook](software/entrenamiento_cnn.ipynb) prepara el corpus por familias visuales, entrena la cabeza de MobileNetV2 y aplica ajuste fino. El modelo final obtuvo 61 aciertos sobre 76 ejemplos reservados y F1 macro de 0,797.

Los archivos [modelo.keras](resultados/modelo.keras) y [clases.json](resultados/clases.json) forman el contrato con la [EVA 4](../eva4/). La aplicación consume esos pesos y usa el orden del JSON para interpretar la salida de la red.

## Ejecutar la interfaz de escritorio

En Windows con Python 3.12 de 64 bits, abre `Abrir_Evaluacion.cmd`. La primera ejecución instala las dependencias de `software/requirements.txt`. La ventana carga el modelo de `resultados/`. Usa el centauro sintético incluido o elige otra imagen. También puedes usar la [demo web](https://guacho175.github.io/machine-learning-evaluaciones/).

## Entrenamiento y exportación

Para repetir el entrenamiento abre `software/entrenamiento_cnn.ipynb` con Jupyter y proporciona el corpus académico bajo `dataset/`, con su manifiesto, imágenes y particiones. Para inferencia basta el modelo incluido. El [documento de arquitectura](../docs/arquitectura.md) describe el manifiesto y la separación de datos.

La exportación se probó con TensorFlow 2.21.0, Keras 3.15.1, tf2onnx 1.17.0 y ONNX 1.23.2. Con esas dependencias instaladas en Python 3.12, ejecuta desde la raíz del repositorio:

```sh
python scripts/exportar_modelo.py eva3/resultados/modelo.keras docs/modelo/bestiario.onnx
```
