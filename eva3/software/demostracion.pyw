"""Ventana local para mostrar predicciones del modelo de EVA3."""
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

CARPETA = Path(__file__).resolve().parent.parent
EJEMPLO = Path(__file__).with_name('centauro.jpg')
NOMBRES = {'dragon': 'Dragón occidental alado', 'sirena': 'Sirena de cola de pez'}


def cargar_modelo(resultados):
    import json
    import keras
    clases = json.loads((resultados / 'clases.json').read_text(encoding='utf-8'))
    modelo = keras.models.load_model(resultados / 'modelo.keras', compile=False)
    return modelo, clases


def predecir(modelo, clases, rgb):
    import numpy as np
    from PIL import ImageOps
    entrada = np.asarray(ImageOps.pad(rgb, (96, 96), color=(255, 255, 255)))
    probabilidades = modelo(entrada[None], training=False).numpy()[0]
    return [(clases[i], float(probabilidades[i])) for i in np.argsort(-probabilidades)]


class Demo(ttk.Frame):
    def __init__(self, ventana):
        super().__init__(ventana, padding=24)
        self.pack(fill='both', expand=True)
        self.modelo = None
        self.foto = None
        ttk.Label(self, text='Criaturas mitológicas', font=('Segoe UI', 22, 'bold')).pack(anchor='w')
        ttk.Label(self, text='EVA3 · Clasificación de una imagen').pack(anchor='w', pady=(0, 14))
        acciones = ttk.Frame(self)
        acciones.pack(fill='x')
        ttk.Button(acciones, text='Abrir imagen…', command=self.elegir).pack(side='left')
        ttk.Button(acciones, text='Probar centauro', command=lambda: self.analizar(EJEMPLO)).pack(
            side='left', padx=8)
        self.estado = tk.StringVar(value='Selecciona una imagen o prueba el ejemplo incluido.')
        ttk.Label(self, textvariable=self.estado).pack(anchor='w', pady=10)

        panel = ttk.Frame(self)
        panel.pack(fill='both', expand=True)
        panel.columnconfigure(0, minsize=320, weight=1)
        panel.columnconfigure(1, minsize=280, weight=1)
        self.vista = ttk.Label(panel, text='Vista previa', anchor='center')
        self.vista.grid(row=0, column=0, sticky='nsew', padx=(0, 20))
        resultados = ttk.Frame(panel)
        resultados.grid(row=0, column=1, sticky='nsew')
        self.titulo = tk.StringVar(value='Predicción')
        ttk.Label(resultados, textvariable=self.titulo, font=('Segoe UI', 14, 'bold'),
                  wraplength=280).pack(anchor='w', pady=(0, 10))
        self.tabla = ttk.Treeview(resultados, columns=('clase', 'probabilidad'), show='headings',
                                  height=6, selectmode='none')
        self.tabla.heading('clase', text='Clase')
        self.tabla.heading('probabilidad', text='Probabilidad')
        self.tabla.column('clase', width=180)
        self.tabla.column('probabilidad', width=95, anchor='e')
        self.tabla.pack(fill='x')

    def elegir(self):
        ruta = filedialog.askopenfilename(title='Abrir imagen',
                                         filetypes=[('Imágenes', '*.jpg *.jpeg *.png *.webp *.bmp'),
                                                    ('Todos los archivos', '*.*')])
        if ruta:
            self.analizar(Path(ruta))

    def analizar(self, ruta):
        self.estado.set('Analizando… La primera carga puede tardar unos segundos.')
        self.update_idletasks()
        self.tabla.delete(*self.tabla.get_children())
        self.titulo.set('Predicción')
        self.vista.configure(image='', text='Vista previa')
        self.foto = None
        try:
            from PIL import Image, ImageOps, ImageTk


            with Image.open(ruta) as archivo:
                imagen = ImageOps.exif_transpose(archivo).convert('RGB')
            if self.modelo is None:
                self.modelo, self.clases = cargar_modelo(CARPETA / 'resultados')
            predicciones = predecir(self.modelo, self.clases, imagen)
            self.foto = ImageTk.PhotoImage(ImageOps.contain(imagen, (320, 300)))
        except (ImportError, OSError, ValueError) as error:
            self.estado.set('No se pudo analizar la imagen.')
            messagebox.showerror('Evaluación 3', str(error), parent=self.winfo_toplevel())
            return
        self.vista.configure(image=self.foto, text='')
        self.estado.set(ruta.name)
        for clase, probabilidad in predicciones:
            nombre = NOMBRES.get(clase, clase.capitalize())
            self.tabla.insert('', 'end', values=(nombre, f'{probabilidad:.2%}'))
        clase, _ = predicciones[0]
        self.titulo.set(NOMBRES.get(clase, clase.capitalize()))


if __name__ == '__main__':
    os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')
    ventana = tk.Tk()
    ventana.title('Evaluación 3')
    ventana.minsize(700, 480)
    Demo(ventana)
    ventana.mainloop()
