# EVA 4 · Bestiario mitológico

La aplicación Streamlit usa la red entrenada en la EVA 3. Permite seleccionar JPG, PNG o WebP, revisar los seis puntajes y descargar un JSON de evidencia. La [versión pública](https://guacho175.github.io/machine-learning-evaluaciones/) usa el mismo modelo exportado a ONNX y ejecuta la inferencia en el navegador.

## Ejecutar Streamlit localmente

Desde la raíz del repositorio, con Python 3.12 de 64 bits:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r eva4/requirements.txt
.\.venv\Scripts\python.exe -m streamlit run eva4/app.py
```

Abre [localhost:8501](http://localhost:8501/). Para repetir una inferencia directamente en Python:

```powershell
.\.venv\Scripts\python.exe eva4/demostrar_modelo.py docs/ejemplos/dragon.jpg
```

La aplicación local lee `eva3/resultados/modelo.keras` y el orden de clases guardado junto al modelo. El JSON local identifica el archivo Keras. El JSON web identifica la exportación ONNX. Sus huellas de modelo son distintas porque son formatos diferentes.
