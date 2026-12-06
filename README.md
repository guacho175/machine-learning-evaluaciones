# Bestiario mitológico · Evaluaciones 2, 3 y 4

Proyecto de Machine Learning de **Christian Galíndez**. El objetivo es apoyar el etiquetado de ilustraciones para un banco didáctico. El sistema recibe una imagen y sugiere una de seis categorías para que una persona pueda revisar la decisión.

**[Probar el clasificador](https://clasificador.galindezdev.lat/)** · **[Consultar la arquitectura, los contratos y las validaciones](docs/arquitectura.md)**

## Flujo del proyecto

```mermaid
flowchart LR
    A["EVA 2 · Etiquetado y revisión"] -->|Imágenes aceptadas y etiquetas| B["EVA 3 · Preparación, entrenamiento y evaluación"]
    B -->|Pesos Keras y orden de clases| C["EVA 4 · Inferencia con Streamlit"]
    B -->|Exportación ONNX| D["EVA 4 · Inferencia en el navegador"]
    C --> E["Sugerencia, puntajes y evidencia JSON"]
    D --> E
```

| Evaluación | Trabajo realizado | Entregable |
| --- | --- | --- |
| [EVA 2 · Preparación de datos](eva2/) | Revisar, etiquetar o descartar imágenes y exportar las aceptadas | Dataset limpio con CSV de etiquetas. [Software](https://github.com/guacho175/etiquetador-mitologico) · [Demo del etiquetador](https://etiquetador.galindezdev.lat/) |
| [EVA 3 · Entrenamiento](eva3/) | Preparar el corpus, separar familias visuales y entrenar MobileNetV2 | Notebook, modelo Keras, orden de clases y clasificador de escritorio |
| [EVA 4 · Integración](eva4/) | Preparar imágenes nuevas, ejecutar el modelo y registrar la predicción | Aplicación Streamlit y demo web estática con evidencia descargable |

## Estructura del repositorio

```text
eva2/                  Integración y enlaces al etiquetador oficial
eva3/software/         Notebook, interfaz de escritorio y dependencias
eva3/resultados/       Modelo Keras y orden de clases
eva4/software/         Aplicación Streamlit, inferencia y dependencias
scripts/               Exportación del modelo Keras a ONNX
docs/                  Documentación técnica y sitio público de GitHub Pages
```

## Resultados y alcance

- **EVA 3.** El modelo acertó 61 de 76 imágenes reservadas, con 80,26 % de exactitud y F1 macro de 0,797.
- **EVA 4.** La aplicación original acertó 10 de 12 imágenes nuevas del lote académico, en gran parte sintético. En la migración a la web, Keras y ONNX coincidieron en la clase principal de las 12 imágenes cuando ambos recibieron los mismos tensores.
- **Uso previsto.** El modelo siempre elige entre centauro, dragón occidental alado, grifo, Medusa, minotauro y sirena de cola de pez. El puntaje acompaña la revisión humana de los casos ambiguos o fuera de esas categorías.

## Ejecutar la demo en local

Desde la raíz del repositorio:

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Abre [localhost:8000](http://127.0.0.1:8000/). La primera inferencia descarga el modelo y ONNX Runtime Web. La imagen elegida se queda en el dispositivo. La [guía de arquitectura](docs/arquitectura.md) describe cómo reproducir una inferencia y publicar el sitio.

Los datasets e informes académicos quedan fuera del repositorio público. Se incluyen los pesos, el código y seis ilustraciones sintéticas del lote B de la EVA 4, una por clase. Puedes seleccionarlas en la galería del clasificador o cargar una imagen propia. ONNX Runtime Web 1.31.1 conserva su [licencia MIT](docs/runtime/LICENSE) y sus [avisos de terceros](docs/runtime/ThirdPartyNotices.txt).
