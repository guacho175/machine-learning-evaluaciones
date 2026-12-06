"""Prepara el entorno de la evaluación y abre la demostración local."""
import hashlib
import msvcrt
from pathlib import Path
import struct
import subprocess
import sys
import tempfile


def preparar():
    raiz = Path(__file__).resolve().parent.parent
    requisitos = raiz / 'software/requirements.txt'
    entorno = raiz / '.venv'
    python = entorno / 'Scripts/python.exe'
    pythonw = entorno / 'Scripts/pythonw.exe'
    marca = entorno / 'dependencias.sha256'
    if sys.version_info[:2] != (3, 12) or struct.calcsize('P') != 8:
        raise RuntimeError('Se requiere Python 3.12 de 64 bits.')
    identificador = hashlib.sha256(str(raiz).encode('utf-8')).hexdigest()
    bloqueo = Path(tempfile.gettempdir()) / f'evaluacion3-{identificador}.lock'
    with bloqueo.open('a+b') as archivo:
        archivo.seek(0, 2)
        if archivo.tell() == 0:
            archivo.write(b'0')
            archivo.flush()
        archivo.seek(0)
        try:
            msvcrt.locking(archivo.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print('La evaluación ya se está preparando. Espera a que termine.', flush=True)
            return
        try:
            print('Preparando Evaluación 3. La primera apertura puede tardar varios minutos.', flush=True)
            if not python.is_file():
                print('Creando el entorno local...', flush=True)
                subprocess.run([sys.executable, '-m', 'venv', str(entorno)], check=True)
            huella = hashlib.sha256(requisitos.read_bytes()).hexdigest()
            listo = marca.is_file() and marca.read_text(encoding='utf-8').strip() == huella
            if not listo:
                print('Instalando las bibliotecas. Se necesita Internet durante este paso.', flush=True)
                subprocess.run([str(python), '-m', 'pip', 'install', '--disable-pip-version-check',
                                '-r', str(requisitos)], check=True)
                subprocess.run([str(python), '-m', 'pip', 'check'], check=True)
                subprocess.run([str(python), '-c', 'import tkinter, PIL, keras, tensorflow'], check=True)
                marca.write_text(huella, encoding='utf-8')
            print('Abriendo la ventana de clasificación...', flush=True)
            subprocess.Popen([str(pythonw), str(raiz / 'software/demostracion.pyw')],
                             cwd=raiz, creationflags=subprocess.CREATE_NO_WINDOW)
        finally:
            archivo.seek(0)
            msvcrt.locking(archivo.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == '__main__':
    try:
        preparar()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f'No se pudo completar la preparación. {error}', flush=True)
        sys.exit(1)
