import { env, InferenceSession, Tensor } from "./runtime/ort.wasm.min.mjs";

import { reducirRgb } from "./remuestreo.js";

const lado = 96;
const clases = [
  ["centauro", "Centauro"], ["dragon", "Dragón occidental alado"], ["grifo", "Grifo"],
  ["medusa", "Medusa"], ["minotauro", "Minotauro"], ["sirena", "Sirena de cola de pez"],
];
const formato = new Intl.NumberFormat("es-CL", { style: "percent", maximumFractionDigits: 2 });
const archivo = document.querySelector("#archivo");
const muestras = document.querySelectorAll(".muestra");
const conversion = document.querySelector("#conversion");
const estado = document.querySelector("#estado");
const resultados = document.querySelector("#resultados");
const vista = document.querySelector("#vista");
const sinImagen = document.querySelector("#sin-imagen");
const lista = document.querySelector("#puntajes");
const categorias = document.querySelector("#clases");
const panel = document.querySelector(".salida");
let sesion;
let urlVista;
let evidencia;

env.wasm.numThreads = 1;
env.wasm.wasmPaths = new URL("./runtime/", import.meta.url).href;

async function huella(binario) {
  const hash = await crypto.subtle.digest("SHA-256", binario);
  return Array.from(new Uint8Array(hash), byte => byte.toString(16).padStart(2, "0")).join("");
}

function cargarModelo() {
  sesion ??= (async () => {
    const respuesta = await fetch(new URL("./modelo/bestiario.onnx", import.meta.url));
    if (!respuesta.ok) throw new Error("El modelo no está disponible. Intenta recargar la página.");
    const modelo = await respuesta.arrayBuffer();
    const runtime = await InferenceSession.create(modelo, { executionProviders: ["wasm"] });
    return { runtime, sha256: await huella(modelo) };
  })().catch(error => {
    sesion = undefined;
    throw error;
  });
  return sesion;
}

function redondear(valor) {
  const entero = Math.floor(valor);
  return valor - entero === .5 ? entero + entero % 2 : Math.round(valor);
}

async function preparar(imagen) {
  if (imagen.size > 20 * 1024 * 1024) {
    throw new Error("El archivo supera 20 MB. Elige una versión más pequeña.");
  }
  const cabecera = new Uint8Array(await imagen.slice(0, 12).arrayBuffer());
  const tipo = String.fromCharCode(...cabecera);
  const jpg = cabecera[0] === 255 && cabecera[1] === 216 && cabecera[2] === 255;
  const png = cabecera[0] === 137 && tipo.slice(1, 4) === "PNG";
  const webp = tipo.startsWith("RIFF") && tipo.slice(8, 12) === "WEBP";
  if (!jpg && !png && !webp) throw new Error("Usa una imagen JPG, PNG o WebP.");

  const bitmap = await createImageBitmap(imagen).catch(() => {
    throw new Error("No se pudo leer la imagen. Comprueba que el archivo esté completo.");
  });
  try {
    if (bitmap.width * bitmap.height > 24_000_000) {
      throw new Error("La imagen supera 24 megapíxeles. Prueba con una versión más pequeña.");
    }
    const escala = lado / Math.max(bitmap.width, bitmap.height);
    const ancho = Math.max(1, redondear(bitmap.width * escala));
    const alto = Math.max(1, redondear(bitmap.height * escala));
    const lienzo = document.createElement("canvas");
    lienzo.width = bitmap.width;
    lienzo.height = bitmap.height;
    const contexto = lienzo.getContext("2d", { willReadFrequently: true });
    contexto.fillStyle = "#fff";
    contexto.fillRect(0, 0, bitmap.width, bitmap.height);
    contexto.drawImage(bitmap, 0, 0);
    const pixeles = contexto.getImageData(0, 0, bitmap.width, bitmap.height).data;
    const muestra = reducirRgb(pixeles, bitmap.width, bitmap.height, ancho, alto);
    const grises = [];
    for (let i = 0; i < muestra.length; i += 3) {
      grises.push(Math.round(.299 * muestra[i] + .587 * muestra[i + 1] + .114 * muestra[i + 2]));
    }
    grises.sort((a, b) => a - b);
    const sombra = grises[Math.floor((grises.length - 1) * .01)];
    const luz = grises[Math.ceil((grises.length - 1) * .99)];
    if (luz - sombra <= 4 || (luz <= 14 && luz - sombra <= 9)) {
      throw new Error("No hay detalle visual suficiente. Elige una ilustración con el sujeto visible.");
    }
    const x = redondear((lado - ancho) / 2);
    const y = redondear((lado - alto) / 2);
    const rgb = new Float32Array(lado * lado * 3).fill(255);
    for (let fila = 0; fila < alto; fila++) {
      rgb.set(muestra.subarray(fila * ancho * 3, (fila + 1) * ancho * 3), ((y + fila) * lado + x) * 3);
    }
    return {
      entrada: new Tensor("float32", rgb, [1, lado, lado, 3]),
      dimensiones: [bitmap.width, bitmap.height],
    };
  } finally {
    bitmap.close();
  }
}

function mostrar(puntajes) {
  document.querySelector("#clase").textContent = puntajes[0].nombre;
  document.querySelector("#ambiguo").hidden =
    puntajes[0].puntaje >= .6 && puntajes[0].puntaje - puntajes[1].puntaje >= .1;
  lista.replaceChildren(...puntajes.map(({ nombre, puntaje }) => {
    const fila = document.createElement("li");
    const clase = document.createElement("span");
    clase.textContent = nombre;
    const valor = document.createElement("span");
    valor.textContent = formato.format(puntaje);
    const barra = document.createElement("meter");
    barra.max = 1;
    barra.value = puntaje;
    barra.setAttribute("aria-label", nombre);
    fila.append(clase, valor, barra);
    return fila;
  }));
  categorias.hidden = true;
  resultados.hidden = false;
}

async function analizar(obtenerImagen, seleccion) {
  archivo.disabled = true;
  for (const muestra of muestras) {
    muestra.disabled = true;
    muestra.setAttribute("aria-pressed", String(muestra === seleccion));
  }
  conversion.hidden = true;
  panel.setAttribute("aria-busy", "true");
  resultados.hidden = vista.hidden = true;
  categorias.hidden = false;
  sinImagen.hidden = false;
  if (urlVista) URL.revokeObjectURL(urlVista);
  estado.textContent = "Preparando la imagen…";
  try {
    const imagen = await obtenerImagen();
    const { entrada, dimensiones } = await preparar(imagen);
    conversion.textContent = dimensiones.join(" × ") + " → 96 × 96 px · RGB con relleno blanco";
    conversion.hidden = false;
    urlVista = URL.createObjectURL(imagen);
    vista.src = urlVista;
    vista.hidden = false;
    sinImagen.hidden = true;
    estado.textContent = "Cargando el modelo y calculando los puntajes…";
    const { runtime, sha256 } = await cargarModelo();
    const inicio = performance.now();
    const prediccion = await runtime.run({ [runtime.inputNames[0]]: entrada });
    const milisegundos = performance.now() - inicio;
    const salida = [...prediccion[runtime.outputNames[0]].data];
    if (salida.length !== clases.length || salida.some(valor => !Number.isFinite(valor)) ||
        Math.abs(salida.reduce((suma, valor) => suma + valor, 0) - 1) > 1e-4) {
      throw new Error("El modelo devolvió puntajes inesperados.");
    }
    const puntajes = clases.map(([clave, nombre], i) => ({ clave, nombre, puntaje: salida[i] }))
      .sort((a, b) => b.puntaje - a.puntaje);
    evidencia = {
      modelo: "bestiario.onnx",
      sha256_modelo: sha256,
      sha256_imagen: await huella(await imagen.arrayBuffer()),
      forma_entrada: entrada.dims,
      inferida_utc: new Date().toISOString(),
      inferencia_ms: Math.round(milisegundos * 100) / 100,
      puntajes: Object.fromEntries(puntajes.map(({ clave, puntaje }) => [clave, puntaje])),
    };
    estado.textContent = "El modelo elige entre seis clases. Puede equivocarse, incluso con un puntaje alto.";
    mostrar(puntajes);
  } catch (error) {
    estado.textContent = error instanceof Error ? error.message : "No fue posible completar la predicción.";
  } finally {
    archivo.disabled = false;
    archivo.value = "";
    for (const muestra of muestras) muestra.disabled = false;
    panel.setAttribute("aria-busy", "false");
  }
}

archivo.addEventListener("change", () => {
  const imagen = archivo.files[0];
  if (imagen) analizar(() => imagen);
});

for (const muestra of muestras) {
  muestra.addEventListener("click", () => {
    analizar(async () => {
      const respuesta = await fetch(muestra.dataset.imagen);
      if (!respuesta.ok) throw new Error("No se pudo abrir el ejemplo. Prueba con otro.");
      return respuesta.blob();
    }, muestra);
  });
}

document.querySelector("#descargar").addEventListener("click", () => {
  const enlace = document.createElement("a");
  const datos = new Blob([JSON.stringify(evidencia, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(datos);
  enlace.href = url;
  enlace.download = "evidencia-bestiario.json";
  enlace.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
