// Bicúbico separable con el soporte ampliado al reducir imágenes, como Pillow.
function bicubico(x) {
  x = Math.abs(x);
  if (x < 1) return ((1.5 * x - 2.5) * x) * x + 1;
  if (x < 2) return ((-.5 * x + 2.5) * x - 4) * x + 2;
  return 0;
}

function filtros(origen, destino) {
  const escala = origen / destino;
  const paso = Math.max(1, escala);
  return Array.from({ length: destino }, (_, i) => {
    const centro = (i + .5) * escala;
    const desde = Math.max(0, Math.floor(centro - 2 * paso + .5));
    const hasta = Math.min(origen, Math.floor(centro + 2 * paso + .5));
    const pesos = Array.from({ length: hasta - desde },
      (_, j) => bicubico((desde + j + .5 - centro) / paso));
    const suma = pesos.reduce((total, peso) => total + peso, 0);
    return { desde, pesos: pesos.map(peso => peso / suma) };
  });
}

export function reducirRgb(pixeles, ancho, alto, nuevoAncho, nuevoAlto) {
  const horizontal = filtros(ancho, nuevoAncho);
  const vertical = filtros(alto, nuevoAlto);
  const intermedio = new Uint8ClampedArray(nuevoAncho * alto * 3);
  for (let y = 0; y < alto; y++) {
    for (let x = 0; x < nuevoAncho; x++) {
      const { desde, pesos } = horizontal[x];
      const entrada = (y * ancho + desde) * 4;
      const salida = (y * nuevoAncho + x) * 3;
      for (let canal = 0; canal < 3; canal++) {
        let valor = 0;
        for (let j = 0; j < pesos.length; j++) valor += pixeles[entrada + 4 * j + canal] * pesos[j];
        intermedio[salida + canal] = Math.round(valor);
      }
    }
  }
  const reducido = new Uint8ClampedArray(nuevoAncho * nuevoAlto * 3);
  const fila = nuevoAncho * 3;
  for (let y = 0; y < nuevoAlto; y++) {
    const { desde, pesos } = vertical[y];
    for (let i = 0; i < fila; i++) {
      let valor = 0;
      for (let j = 0; j < pesos.length; j++) valor += intermedio[(desde + j) * fila + i] * pesos[j];
      reducido[y * fila + i] = Math.round(valor);
    }
  }
  return reducido;
}
