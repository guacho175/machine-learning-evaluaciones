# Evaluaciones de Machine Learning

Portafolio académico de Christian Galíndez. Reúne cuatro evaluaciones con código ejecutable, desde el entrenamiento de redes neuronales hasta una aplicación que usa el modelo en el navegador.

**[Abrir la demo pública de Bestiario mitológico](https://guacho175.github.io/machine-learning-evaluaciones/)**

| Evaluación | Qué contiene | Cómo usarla |
| --- | --- | --- |
| [EVA 1](eva1/) | Notebook de clasificación de personajes de Los Simpson y comparación de dos redes densas | Google Colab |
| [EVA 2](https://github.com/guacho175/etiquetador-mitologico) | Etiquetador manual de imágenes con revisión, descarte y exportación a un dataset limpio | [Demo web](https://etiquetador.galindezdev.lat/) o Python y Tkinter |
| [EVA 3](eva3/) | Notebook de entrenamiento de MobileNetV2, pesos Keras y ventana de clasificación | Python y Tkinter |
| [EVA 4](eva4/) | Aplicación original en Streamlit y versión estática del clasificador de seis criaturas | Navegador o Streamlit local |

## Demo web

El sitio usa los pesos de la EVA 3 exportados a ONNX, con entrada RGB de 96 × 96 y seis salidas. ONNX Runtime Web calcula los puntajes mediante WebAssembly. La página, el modelo y el runtime se sirven como archivos estáticos. La ilustración elegida se procesa en el dispositivo y la web permite descargar un JSON con los puntajes y las huellas SHA-256.

La demo está pensada para imágenes de centauros, dragones occidentales alados, grifos, Medusa, minotauros y sirenas de cola de pez. Siempre elige entre esas clases. El navegador y Pillow pueden decodificar o componer ciertas imágenes de manera diferente, por lo que los puntajes pueden variar entre la web y Streamlit.

Para abrir el sitio en local desde la raíz del repositorio:

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Visita [localhost:8000](http://127.0.0.1:8000/). La primera clasificación descarga el modelo y el runtime.

## Alojamiento

- **GitHub Pages** sirve la carpeta `docs/` de la rama `main` con GitHub Free para repositorios públicos. La aplicación sigue disponible con la VM apagada. [Límites de GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- **Cloudflare Pages** puede servir `docs/` sin comando de compilación. Ofrece solicitudes estáticas gratuitas y un límite de 25 MiB por archivo. [Límites](https://developers.cloudflare.com/pages/platform/limits/) · [Solicitudes estáticas](https://developers.cloudflare.com/pages/functions/routing/)
- **Vercel Hobby** también permite servir `docs/` como sitio estático. Está destinado a proyectos personales y no comerciales, con cuotas de uso. [Plan Hobby](https://vercel.com/docs/plans/hobby)

## Datos y dependencias

Se incluyen el código, los pesos y dos ilustraciones sintéticas originales usadas para la demostración. Los notebooks se publican sin celdas ejecutadas ni imágenes incrustadas. Los datasets, las actas y los informes de entrega se conservan por separado. El corpus base de EVA 3 contiene registros sin licencia identificada. Los pesos de EVA 3 parten de MobileNetV2 con pesos ImageNet de Keras.

La demo distribuye ONNX Runtime Web 1.31.1 con su [licencia MIT](docs/runtime/LICENSE) y [avisos de terceros](docs/runtime/ThirdPartyNotices.txt). Las ilustraciones sintéticas incluidas pertenecen al lote de pruebas B de la EVA 4.
