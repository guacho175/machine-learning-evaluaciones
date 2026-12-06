"""Construye la versión de trabajo de EVA3 desde la exportación limpia de EVA2."""
import argparse
import csv
import hashlib
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from sklearn.model_selection import GroupShuffleSplit

DRAGONES = {
    166, 205, 233, 278, 341, 351, 415, 421, 427, 429, 456, 460, 467,
    471, 534, 535, 536, 537, 539, 540, 541, 542, 543, 544, 548, 549,
    550, 551, 552, 553, 556, 557, 558, 559, 560, 561, 562, 563, 564,
    565, 566, 567, 568, 569,
}
# Exclusiones por encuadre, anatomía ambigua, múltiples vistas o marcas visibles.
EXCLUIR = {
    'centauro': {613, 631, 745, 985},
    'grifo': {510, 513, 813, 888, 889, 890},
    'medusa': {503, 796, 786, 913, 914, 915, 922, 1088, 1090, 1119},
    'minotauro': {844, 845, 853, 969},
    'sirena': {828, 837, 838, 840, 841},
}
# Familias vistas en las hojas de contacto, incluso con identificadores distintos.
FAMILIAS = [
    (752, 754), (753, 760), (757, 758, 761, 765), (762, 763, 764, 766),
    (978, 991), (5, 601), (488, 489, 726), (491, 603, 728), (391, 724),
    (799, 802, 803), (806, 807, 809), (527, 528, 531, 533),
    (493, 494, 495, *range(580, 593)), (867, 868, 869, 870),
    (959, 960), (962, 965), (866, 963, 964, 967), (576, 859), (850, 851),
    (507, 792), (653, 656), (663, 664), (892, 896), (1096, 1101),
    (773, 777, 779, 781, 783), (147, 148), (632, 685), (817, 818, 819),
    (639, 739, 740), (643, 737), (927, 936, 938),
    (539, 541), (548, 549, 550), (556, 557, 558, 559),
]


def leer(ruta):
    with ruta.open(encoding='utf-8-sig', newline='') as archivo:
        return list(csv.DictReader(archivo))


def escribir(ruta, filas):
    with ruta.open('w', encoding='utf-8', newline='') as archivo:
        writer = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        writer.writeheader()
        writer.writerows(filas)


def huella(imagen):
    gris = ImageOps.fit(imagen.convert('L'), (17, 16))
    pixeles = np.asarray(gris)
    return int.from_bytes(np.packbits(pixeles[:, 1:] > pixeles[:, :-1]).tobytes(), 'big')


def particionar(filas):
    for clase in sorted({r['clase'] for r in filas}):
        ejemplos = [r for r in filas if r['clase'] == clase]
        grupos = [r['grupo'] for r in ejemplos]
        mejor = (float('inf'), None)
        for semilla in range(42, 242):
            divisor = GroupShuffleSplit(n_splits=1, test_size=.30, random_state=semilla)
            train, resto = next(divisor.split(ejemplos, groups=grupos))
            divisor = GroupShuffleSplit(n_splits=1, test_size=.5, random_state=semilla)
            val, test = next(divisor.split(resto, groups=[grupos[i] for i in resto]))
            conjuntos = {'train': train, 'val': resto[val], 'test': resto[test]}
            if all(len({grupos[i] for i in ids}) >= 4 for ids in conjuntos.values()):
                error = sum(abs(len(ids) / len(ejemplos) - objetivo)
                            for ids, objetivo in zip(conjuntos.values(), (.7, .15, .15)))
                if error < mejor[0]:
                    mejor = (error, conjuntos)
        if mejor[1] is None:
            raise ValueError(f'Grupos insuficientes: {clase}')
        for particion, ids in mejor[1].items():
            for i in ids:
                ejemplos[i]['particion'] = particion


def preparar(origen, fuentes, destino):
    destino.mkdir(parents=True, exist_ok=False)
    metadata = {Path(r['imagen']).name: r for r in leer(fuentes)}
    registros = []
    hashes = {}
    exclusiones = []
    for r in leer(origen / 'etiquetas_finales.csv'):
        ruta = origen / r['imagen']
        clase, numero = r['etiqueta'], int(ruta.stem.split('_')[-1])
        if clase == 'dragon' and numero not in DRAGONES:
            exclusiones.append({'imagen': ruta.name, 'clase': clase,
                                'motivo': 'Fuera de selección visual de dragón occidental alado'})
            continue
        if numero in EXCLUIR.get(clase, set()):
            exclusiones.append({'imagen': ruta.name, 'clase': clase,
                                'motivo': 'Revisión visual: encuadre, rasgo ambiguo, montaje o marca'})
            continue
        meta = metadata[ruta.name]
        with Image.open(ruta) as im:
            im.load()
            ancho, alto = im.size
            hashes[ruta.name] = (huella(im), huella(ImageOps.mirror(im)))
        registros.append(dict(imagen=f'imagenes/{clase}/{ruta.name}', clase=clase,
                              ancho=ancho, alto=alto, grupo=ruta.stem, particion='',
                              fuente=meta['fuente'], url=meta['pagina_origen'],
                              licencia=meta['licencia'], sha256=hashlib.sha256(ruta.read_bytes()).hexdigest()))
    padres = {r['grupo']: r['grupo'] for r in registros}

    def raiz(id_):
        while padres[id_] != id_:
            id_ = padres[id_]
        return id_

    def unir(a, b):
        a, b = sorted((raiz(a), raiz(b)))
        padres[b] = a

    for familia in FAMILIAS:
        ids = [f'img_{n:05d}' for n in familia if f'img_{n:05d}' in padres]
        for id_ in ids[1:]:
            unir(ids[0], id_)
    vistos = {}
    for i, r in enumerate(registros):
        nombre = Path(r['imagen']).name
        meta = metadata[nombre]
        titulo = re.sub(r'\W+', ' ', meta['titulo'].lower()).strip()
        claves = [('obra', meta['grupo_obra']), ('archivo', meta['url_archivo'])]
        if len(titulo) >= 30:
            claves.append(('título', titulo))
        for tipo, valor in claves:
            if valor:
                clave = (r['clase'], tipo, valor)
                unir(r['grupo'], vistos.setdefault(clave, r['grupo']))
        h, _ = hashes[nombre]
        for otro in registros[:i]:
            if otro['clase'] == r['clase']:
                if min((h ^ k).bit_count() for k in hashes[Path(otro['imagen']).name]) <= 12:
                    unir(r['grupo'], otro['grupo'])
    for r in registros:
        r['grupo'] = raiz(r['grupo'])
    particionar(registros)
    assert len({r['sha256'] for r in registros}) == len(registros)
    for r in registros:
        salida = destino / r['imagen']
        salida.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origen / r['imagen'], salida)
    escribir(destino / 'manifest.csv', registros)
    escribir(destino / 'exclusiones.csv', exclusiones)
    resumen = defaultdict(dict)
    for clase in sorted({r['clase'] for r in registros}):
        for split in ('train', 'val', 'test'):
            subset = [r for r in registros if r['clase'] == clase and r['particion'] == split]
            resumen[clase][split] = {'imagenes': len(subset), 'grupos': len({r['grupo'] for r in subset})}
    (destino / 'resumen.json').write_text(json.dumps(resumen, indent=2), encoding='utf-8')
    print(json.dumps(resumen, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('origen', type=Path)
    parser.add_argument('fuentes', type=Path)
    parser.add_argument('destino', type=Path)
    args = parser.parse_args()
    preparar(args.origen, args.fuentes, args.destino)
