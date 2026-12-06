# EVA 4 · Integración y despliegue

Esta etapa convierte el modelo de la [EVA 3](../eva3/) en una aplicación para consultar ilustraciones nuevas. La interfaz permite abrir una imagen, revisar los seis puntajes y descargar evidencia. La [demo pública](https://guacho175.github.io/machine-learning-evaluaciones/) ejecuta ONNX en el navegador. La variante local en `software/` usa Streamlit y Keras.

## Ejecutar Streamlit localmente

Desde la raíz del repositorio con Python 3.12 de 64 bits:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r eva4/software/requirements.txt
.\.venv\Scripts\python.exe -m streamlit run eva4/software/app.py
```

Abre [localhost:8501](http://localhost:8501/).

## Reproducir una inferencia

```powershell
.\.venv\Scripts\python.exe eva4/software/demostrar_modelo.py docs/ejemplos/dragon.jpg
```

La aplicación local lee el [modelo Keras y el orden de clases](../eva3/resultados/). El JSON de la demo pública identifica el archivo ONNX. La [guía de arquitectura](../docs/arquitectura.md) explica cómo comparar las evidencias y qué se verificó antes de publicar.
