# EVA 3 · Entrenamiento y clasificación de criaturas

**MobileNetV2 para sugerir una de seis categorías de un banco didáctico.** El modelo recibe ilustraciones etiquetadas en la [EVA 2](../eva2/) y sus pesos alimentan la aplicación de la [EVA 4](../eva4/).

**[Probar este modelo en el navegador](https://clasificador.galindezdev.lat/#clasificar)** · **[Ver el notebook de entrenamiento](software/entrenamiento_cnn.ipynb)** · **[Abrir la versión de escritorio](#ejecutar-la-interfaz-de-escritorio)**

![La aplicación web muestra la ilustración de un centauro y los puntajes de las seis categorías](evidencias/inferencia-web.png)

*Captura de la EVA 4 con una ilustración sintética. La aplicación ejecuta una exportación ONNX del modelo entrenado en esta evaluación. La ventana de escritorio original usa los pesos Keras.*

## Resultados en las 76 imágenes reservadas

Se comparó el corpus inicial con una versión ampliada con 46 ilustraciones de dragón, incorporadas únicamente al entrenamiento. Los conjuntos de validación y prueba se conservaron. Cada familia visual quedó en una sola partición.

| Indicador | Corpus inicial | Corpus ampliado |
| --- | ---: | ---: |
| Exactitud | 73,68 % | **80,26 %** |
| F1 macro | 0,727 | **0,797** |
| Exhaustividad de dragón | 66,67 % | **83,33 %** |

El modelo final acertó **61 de 76** ejemplos. F1 macro da el mismo peso a las seis clases. La matriz permite revisar cuáles se confundieron.

![Matriz de confusión de MobileNetV2 para centauro, dragón, grifo, Medusa, minotauro y sirena](evidencias/matriz-confusion.png)

<details>
<summary>Curvas originales de entrenamiento</summary>

![Curvas de entrenamiento y validación durante las fases de cabeza y ajuste fino](evidencias/curvas-entrenamiento.png)

</details>

## Ejecutar la interfaz de escritorio

En Windows con Python 3.12 de 64 bits, abre `Abrir_Evaluacion.cmd`. La primera ejecución instala las dependencias de `software/requirements.txt`. La ventana carga el modelo de `resultados/`. Usa el centauro sintético incluido o elige otra imagen.

## Entrenamiento y exportación

Para repetir el entrenamiento abre `software/entrenamiento_cnn.ipynb` con Jupyter y proporciona el corpus académico bajo `dataset/`, con su manifiesto, imágenes y particiones. Para inferencia basta el modelo incluido. El [documento de arquitectura](../docs/arquitectura.md) explica la separación de datos y el contrato de inferencia.

Los archivos [modelo.keras](resultados/modelo.keras) y [clases.json](resultados/clases.json) forman el contrato con la [EVA 4](../eva4/). La exportación se probó con TensorFlow 2.21.0, Keras 3.15.1, tf2onnx 1.17.0 y ONNX 1.23.2. Desde la raíz del repositorio:

```sh
python scripts/exportar_modelo.py eva3/resultados/modelo.keras docs/modelo/bestiario.onnx
```


## Preparar el corpus desde la EVA 2

La preparación documenta el paso de las etiquetas de la EVA 2 al manifiesto de entrenamiento de la EVA 3. Requiere Python 3.12, NumPy, Pillow y scikit-learn. Los insumos académicos originales se conservan fuera del repositorio.

~~~sh
python scripts/preparar_eva3.py DATASET_LIMPIO_EVA2 MANIFIESTO_DE_FUENTES COPIA_EVA3_V3/datos
python scripts/ampliar_eva3_v4.py COPIA_EVA3_V3 CARPETA_CANDIDATAS ETIQUETADOR_ESCRITORIO MANIFIESTO_DE_FUENTES
~~~

El primer script agrupa familias visuales y escribe las particiones. El segundo requiere una copia de trabajo con datos V3 y las fichas y la selección de candidatas. Lee el código de escritorio del [etiquetador](https://github.com/guacho175/etiquetador-mitologico) para registrar las decisiones. Escribe sobre la copia de trabajo y agrega las candidatas aceptadas a entrenamiento. El ZIP académico contiene el corpus final usado en el notebook.
