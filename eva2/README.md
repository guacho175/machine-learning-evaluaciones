# EVA 2 · Etiquetador de criaturas mitológicas

Aplicación de escritorio para revisar imágenes, asignar una de seis categorías, registrar motivos de descarte y exportar el dataset limpio. Las decisiones se guardan en un CSV local.

En Windows, instala Python 3.12 de 64 bits con Tkinter. Crea la carpeta `imagenes_para_etiquetar` junto al lanzador y coloca allí tus JPG, JPEG o PNG. Abre `ABRIR_ETIQUETADOR.cmd`. La primera ejecución prepara el entorno e instala Pillow.

Para abrir otra carpeta desde PowerShell, después de ejecutar el lanzador:

```powershell
.\.venv\Scripts\python.exe -m software --images "C:\ruta\a\imagenes"
```

Para probar sin preparar imágenes propias, copia los dos JPG sintéticos de [EVA 3](../eva3/software/centauro.jpg) y de la [demo web](../docs/ejemplos/dragon.jpg) a `imagenes_para_etiquetar`. Los insumos y decisiones del ejercicio académico se guardan fuera de este repositorio.
