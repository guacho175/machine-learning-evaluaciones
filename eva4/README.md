# EVA 4 · Integración y despliegue

Esta etapa convierte el modelo de la [EVA 3](../eva3/) en una aplicación para consultar ilustraciones nuevas. La demo pública presenta seis ejemplos listos para probar, uno por clase. También admite una imagen propia en JPG, PNG o WebP. Muestra la conversión a RGB de 96 × 96 con relleno blanco, los seis puntajes y un JSON de evidencia. La [demo pública](https://clasificador.galindezdev.lat/) ejecuta ONNX en el navegador. La variante local en `software/` usa Streamlit y Keras.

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


## Repetir las pruebas y el benchmark de la entrega

Los scripts usan los pesos versionados y leen el manifiesto y las imágenes del ZIP académico de la EVA 4. Extrae el ZIP y usa una carpeta de salida aparte para preservar los resultados de la entrega.

~~~powershell
.\.venv\Scripts\python.exe eva4/software/probar_modelo.py --entrega RUTA_A_Galindez_U4 --salida RUTA_DE_RESULTADOS
.\.venv\Scripts\python.exe eva4/software/medir_modelo.py --entrega RUTA_A_Galindez_U4 --salida RUTA_DE_RESULTADOS
~~~
