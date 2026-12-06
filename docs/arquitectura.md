# Arquitectura y validación del Bestiario mitológico

## Objetivo y recorrido

Dada una ilustración, presentar una categoría sugerida y dejar evidencia reproducible de la inferencia. Las tres evaluaciones corresponden a etapas distintas del mismo proyecto.

| Etapa | Entrada | Proceso | Salida |
| --- | --- | --- | --- |
| [EVA 2](../eva2/) | Ilustraciones candidatas | Revisión manual, asignación de clase y justificación de descartes | Archivos aceptados organizados por clase, CSV de etiquetas y resumen de exportación |
| [EVA 3](../eva3/) | Base etiquetada de la EVA 2 y obras adicionales con procedencia registrada | Depuración, partición por familias visuales, entrenamiento de la cabeza y ajuste fino de MobileNetV2 | Modelo Keras, orden de clases y métricas del conjunto reservado |
| [EVA 4](../eva4/) | Modelo entrenado, orden de clases e imagen nueva | Decodificación, ajuste a 96 × 96, inferencia y ordenación de puntajes | Clase sugerida, probabilidad por clase y evidencia JSON |

## Contrato de datos y modelo

La exportación de la EVA 2 aporta las imágenes y las etiquetas de partida. En la EVA 3 se prepara un manifiesto de entrenamiento con un registro por imagen. Los campos operativos son `imagen` (ruta relativa), `clase`, `grupo` (familia visual), `particion` y `sha256`. Los campos de dimensión, procedencia, licencia e incorporación permiten auditar esa preparación. El CSV del etiquetador y el manifiesto de entrenamiento corresponden a etapas distintas.

El corpus final contiene 408 imágenes de entrenamiento, 77 de validación y 76 de prueba. Cada familia visual queda dentro de una sola partición para reducir el riesgo de fuga. Las 46 ilustraciones adicionales de dragón se usaron únicamente en entrenamiento y se conservaron las mismas particiones de validación y prueba para comparar los experimentos.

El contrato de inferencia es el siguiente:

| Elemento | Especificación |
| --- | --- |
| Entrada de la interfaz | JPG, PNG o WebP. En las demos de EVA 4, hasta 20 MB y 24 megapíxeles |
| Preparación | Orientación de imagen, RGB, ajuste proporcional con relleno blanco a 96 × 96 |
| Entrada al modelo | Tensor `[1, 96, 96, 3]` con píxeles de 0 a 255. La primera capa normaliza internamente |
| Salida | Seis puntajes softmax en el orden de [clases.json](../eva3/resultados/clases.json) |
| Evidencia | SHA-256 de la imagen y del modelo utilizado, forma del tensor, hora UTC y puntajes |

## Validación

| Comprobación | Resultado registrado |
| --- | --- |
| Evaluación reservada de EVA 3 | 61 de 76 aciertos · 80,26 % de exactitud · F1 macro 0,797 |
| Pruebas académicas de EVA 4 | 27 casos en total, sin fallas técnicas. En las 12 imágenes nuevas, 10 aciertos |
| Paridad Keras–ONNX | 12 imágenes con la misma clase principal; diferencia absoluta máxima de 0,00000279 al entregar a ambos runtimes el mismo tensor RGB |
| Prueba funcional pública | Clasificación del dragón incluido y descarga del JSON en GitHub Pages |

La paridad comprueba que se conservaron las salidas al exportar el modelo. Canvas y Pillow pueden decodificar o componer imágenes de forma diferente, sobre todo con transparencias. Por eso la inferencia completa desde el archivo puede dar puntajes ligeramente distintos. Los 12 casos de EVA 4 forman una muestra pequeña, en gran parte sintética.

Para repetir la prueba del dragón, abre la [demo pública](https://guacho175.github.io/machine-learning-evaluaciones/), pulsa **Probar con un dragón** y descarga la evidencia. Luego ejecuta el comando de la [guía de EVA 4](../eva4/) sobre el mismo archivo. Compara la huella de imagen, la clase principal y los puntajes. La huella del modelo identifica el archivo que se ejecutó, por lo que cambia entre Keras y ONNX.

## Despliegue

GitHub Pages publica `docs/` desde la rama `main`. El navegador descarga la página, la exportación ONNX y el runtime WebAssembly desde el mismo origen y ejecuta el modelo localmente. La versión pública funciona sin la máquina virtual que alojó el prototipo Streamlit.

Para alojar los mismos archivos en Cloudflare Pages, selecciona `docs/` como directorio de salida y deja vacío el comando de compilación. El tamaño máximo permitido por archivo es de 25 MiB. En Vercel, `docs/` también puede publicarse como sitio estático en el plan Hobby para uso personal y no comercial. [Límites de Cloudflare Pages](https://developers.cloudflare.com/pages/platform/limits/) · [Vercel Hobby](https://vercel.com/docs/plans/hobby)

## Publicación alternativa en Cloudflare

El sitio es estático y ejecuta el modelo con WebAssembly en el navegador. Streamlit fue el prototipo desplegado en Google Compute Engine. La app original también se puede ejecutar en local. Las versiones estáticas funcionan con la máquina virtual apagada.

El archivo `wrangler.jsonc` prepara la publicación en Cloudflare Workers Static Assets. Con el perfil de Cloudflare del proyecto autenticado, verifica la configuración con `npx wrangler deploy --dry-run --profile cuenta2`. El dominio principal se conserva en GitHub Pages hasta verificar el nuevo alojamiento.
