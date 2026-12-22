"""Punto de entrada principal de ALIEN / GEMMA OS.

Este archivo inicia la aplicacion de escritorio y centraliza la
preparacion del entorno antes de cargar avatar.py.
"""

import os
import sys
import traceback
from pathlib import Path


RAIZ = Path(__file__).resolve().parent


def preparar_entorno():
    os.chdir(RAIZ)
    sys.path.insert(0, str(RAIZ))
    os.environ["GEMMA_ROOT"] = str(RAIZ)

    for nombre, contenido in (
        ("radicados.json", '{"procesos": []}'),
        ("config_ui.json", '{"modo": "nordic", "acento": "#8B8DF8"}'),
        ("fuente_audio.json", '{"modo": "ambos"}'),
    ):
        ruta = RAIZ / nombre
        if not ruta.exists():
            try:
                ruta.write_text(contenido, encoding="utf-8")
            except OSError:
                pass

    try:
        import plataforma
        plataforma.preparar_entorno_qt()
    except Exception:
        pass


def main():
    preparar_entorno()
    try:
        import avatar
        return int(avatar.main())
    except SystemExit:
        raise
    except BaseException as error:
        traceback.print_exc()
        mensaje = "GEMMA OS no pudo iniciarse:\n\n" + str(error)
        if sys.platform.startswith("win"):
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, mensaje, "GEMMA OS", 0x10)
            except Exception:
                pass
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
