"""Construye el dataset V4 sobre una copia de V3 y registra la revisión en EVA2."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import sys
from urllib.parse import unquote, urlsplit

from PIL import Image, ImageOps

from preparar_eva3 import escribir, huella, leer


def rasgos(imagen):
    rgb = imagen.convert('RGB')
    return {huella(rgb), huella(ImageOps.mirror(rgb))}


def identificadores_obra(fila):
    claves = set()
    for campo in ('pagina_origen', 'url_archivo'):
        if fila.get(campo):
            url = urlsplit(fila[campo])
            claves.add((url.netloc.lower(), unquote(url.path).replace(' ', '_').casefold()))
    for campo in ('id_fuente', 'grupo_obra'):
        if fila.get(campo):
            claves.add(('identificador', fila[campo]))
    if fila.get('id', '').startswith('wc_'):
        claves.add(('identificador', 'commons:' + fila['id'][3:]))
    return claves


def ampliar(raiz, trabajo, software, metadatos_eva2):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(software))
    from software.core import DatasetSession

    datos = raiz / 'datos'
    manifiesto = leer(datos / 'manifest.csv')
    eva2 = {Path(r['imagen']).name: r for r in leer(metadatos_eva2)}
    locales = json.loads((trabajo / 'local.json').read_text(encoding='utf-8'))
    publicas = json.loads((trabajo / 'publicas.json').read_text(encoding='utf-8'))
    extras = trabajo / 'publicas_nuevas.json'
    if extras.is_file():
        publicas.extend(json.loads(extras.read_text(encoding='utf-8')))
    criterios = leer(trabajo / 'seleccion.csv')
    seleccion = {r['id']: r['criterio'] for r in criterios}
    candidatas = [dict(r, id=Path(r['imagen']).stem) for r in locales] + publicas
    if len(seleccion) != len(criterios) or seleccion.keys() - {r['id'] for r in candidatas}:
        raise ValueError('La selección contiene IDs repetidos o ausentes de las fichas')
    if any(not criterio.strip() for criterio in seleccion.values()):
        raise ValueError('Cada candidata preseleccionada requiere un motivo visual')
    if any(r['imagen'].startswith('imagenes/dragon/v4_') for r in manifiesto):
        raise ValueError('Se requiere una copia limpia del manifiesto V3')
    preparadas = trabajo / 'candidatas_normalizadas'
    preparadas.mkdir(exist_ok=True)
    sesion = DatasetSession([Path(r['ruta']) for r in candidatas], datos / 'revision_etiquetador_v4.csv')
    referencias = {}
    origenes = set()
    hashes = {r['sha256'] for r in manifiesto}
    for r in manifiesto:
        nombre = Path(r['imagen']).name
        meta = eva2[nombre]
        with Image.open(datos / r['imagen']) as im:
            referencias[nombre] = rasgos(im)
        origenes.update(identificadores_obra(meta))
    auditoria = []
    nuevas = []
    for r in candidatas:
        id_ = r['id']
        ruta = Path(r['ruta'])
        decision = 'descartar'
        motivo = r.get('motivo_previo') or 'Fuera de la preselección visual'
        licencia = r['licencia']
        url_licencia = r.get('url_licencia') or {
            'Public domain': 'https://creativecommons.org/publicdomain/mark/1.0/',
            'CC0': 'https://creativecommons.org/publicdomain/zero/1.0/',
        }.get(licencia, '')
        ficha_verificable = bool(r['pagina_origen'] and url_licencia and (
            licencia in {'Public domain', 'CC0'}
            or licencia.startswith(('CC BY ', 'CC BY-SA ')) and r.get('autor')
        ))
        distancia = ''
        vecino = ''
        if not ficha_verificable:
            motivo = 'Ficha de licencia o atribución insuficiente'
        elif id_ in seleccion:
            with Image.open(ruta) as original:
                im = ImageOps.exif_transpose(original).convert('RGBA')
                rgb = Image.new('RGB', im.size, 'white')
                rgb.paste(im, mask=im.getchannel('A'))
                rgb.thumbnail((512, 512))
            archivo = preparadas / f'{id_}.jpg'
            rgb.save(archivo, quality=84)
            digest = hashlib.sha256(archivo.read_bytes()).hexdigest()
            with Image.open(archivo) as im:
                huellas = rasgos(im)
            distancia, vecino = min(((a ^ b).bit_count(), nombre)
                                    for nombre, valores in referencias.items()
                                    for a in huellas for b in valores)
            enlaces = identificadores_obra(r)
            huella_origen = hashlib.sha256(ruta.read_bytes()).hexdigest()
            if digest in hashes or huella_origen in hashes:
                motivo = 'Huella SHA-256 repetida'
            elif enlaces & origenes:
                motivo = 'Coincidencia de ficha, archivo o familia de la obra'
            elif distancia <= 12:
                motivo = f'Huella visual próxima a {vecino}'
            elif len(nuevas) >= 46:
                motivo = 'Candidata apta en reserva. Se alcanzó el objetivo de 90 imágenes'
            else:
                decision = 'dragon'
                motivo = seleccion[id_]
                relativo = f'imagenes/dragon/v4_{id_}.jpg'
                shutil.copyfile(archivo, datos / relativo)
                nuevas.append(dict(imagen=relativo, clase='dragon', ancho=rgb.width, alto=rgb.height,
                    grupo=f'v4_{id_}', particion='train', fuente=r['fuente'],
                    url=r['pagina_origen'], licencia=r['licencia'], sha256=digest))
                referencias[id_] = huellas
                origenes.update(enlaces)
                hashes.update((digest, huella_origen))
        sesion.set_label(ruta, decision, motivo if decision == 'descartar' else '', save=False)
        auditoria.append(dict(id=id_, decision=decision, motivo=motivo,
            decision_eva2=r.get('decision_previa',''), motivo_eva2=r.get('motivo_previo',''),
            titulo=r['titulo'], fuente=r['fuente'], autor=r.get('autor',''),
            pagina_origen=r['pagina_origen'], url_archivo=r['url_archivo'],
            licencia=licencia, url_licencia=url_licencia,
            criterio_visual=seleccion.get(id_, ''), distancia_dhash=distancia, vecino_dhash=vecino,
            archivo_v4=relativo if decision == 'dragon' else '',
            cambios='JPEG RGB, proporciones conservadas, máx. 512 px; fondo blanco si era transparente'
            if decision == 'dragon' else ''))
    if not nuevas:
        raise ValueError('Ninguna incorporación superó los controles')
    sesion.save_atomic()
    escribir(datos / 'auditoria_dragon_v4.csv', auditoria)
    escribir(datos / 'incorporaciones_v4.csv', nuevas)
    final = manifiesto + nuevas
    escribir(datos / 'manifest.csv', final)
    resumen = {}
    for clase in sorted({r['clase'] for r in final}):
        resumen[clase] = {}
        for split in ('train', 'val', 'test'):
            filas = [r for r in final if r['clase'] == clase and r['particion'] == split]
            resumen[clase][split] = {'imagenes': len(filas), 'grupos': len({r['grupo'] for r in filas})}
    (datos / 'resumen.json').write_text(json.dumps(resumen, indent=2), encoding='utf-8')
    print('Revisión:',len(auditoria),'incorporaciones:',Counter(r['fuente'] for r in nuevas))
    print('Total dragón:',44+len(nuevas))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('raiz', 'trabajo', 'software', 'metadatos_eva2'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    ampliar(args.raiz, args.trabajo, args.software, args.metadatos_eva2)
