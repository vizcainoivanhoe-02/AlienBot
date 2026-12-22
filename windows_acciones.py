import os
import re
import shutil
import subprocess
import webbrowser
from pathlib import Path
from urllib.parse import quote_plus

import plataforma


ALIAS_APLICACIONES = {
    "explorador": "explorer.exe",
    "archivos": "explorer.exe",
    "bloc": "notepad.exe",
    "notepad": "notepad.exe",
    "calculadora": "calc.exe",
    "terminal": "wt.exe",
    "powershell": "powershell.exe",
    "navegador": "msedge.exe",
    "edge": "msedge.exe",
    "chrome": "chrome.exe",
    "word": "winword.exe",
    "excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "codigo": "code.exe",
    "vscode": "code.exe",
}

CARPETA_DOCUMENTOS = Path.home() / "Documents"


def _texto_resultado(ok, mensaje, datos=None):
    return {"ok": bool(ok), "mensaje": str(mensaje), "datos": datos or {}}


def abrir_aplicacion(nombre, argumentos=None):
    clave = re.sub(r"[^a-z0-9]+", "", str(nombre or "").lower())
    executable = ALIAS_APLICACIONES.get(clave)
    if executable:
        comando = [executable] + list(argumentos or [])
    else:
        limpio = str(nombre or "").strip()
        if not limpio:
            return _texto_resultado(False, "Indica el nombre de la aplicación.")
        if not re.fullmatch(r"[A-Za-z0-9 ._\\-]+", limpio):
            return _texto_resultado(False, "Nombre de aplicación no permitido.")
        comando = [limpio] + list(argumentos or [])
    try:
        subprocess.Popen(comando, shell=False)
        return _texto_resultado(True, f"Aplicación abierta: {nombre}.")
    except Exception as error:
        return _texto_resultado(False, f"No pude abrir {nombre}: {error}")


def abrir_carpeta(ruta):
    destino = os.path.abspath(os.path.expanduser(str(ruta or CARPETA_DOCUMENTOS)))
    if not os.path.isdir(destino):
        os.makedirs(destino, exist_ok=True)
    try:
        subprocess.Popen(["explorer.exe", destino], shell=False)
        return _texto_resultado(True, f"Carpeta abierta: {destino}.", {"ruta": destino})
    except Exception as error:
        return _texto_resultado(False, f"No pude abrir la carpeta: {error}")


def abrir_archivo(ruta):
    destino = os.path.abspath(os.path.expanduser(str(ruta or "").strip()))
    if not destino or not os.path.isfile(destino):
        return _texto_resultado(False, "Indica una ruta de archivo existente.")
    try:
        os.startfile(destino)
        return _texto_resultado(True, f"Archivo abierto: {destino}.", {"ruta": destino})
    except Exception as error:
        return _texto_resultado(False, f"No pude abrir el archivo: {error}")


def cerrar_aplicacion(nombre, confirmar=False):
    if not confirmar:
        return _texto_resultado(False, "Cerrar una aplicación requiere confirmación explícita.")
    try:
        import psutil
    except ImportError:
        return _texto_resultado(False, "Falta psutil para cerrar aplicaciones.")
    objetivo = re.sub(r"\.exe$", "", str(nombre or "").lower()).strip()
    if not objetivo:
        return _texto_resultado(False, "Indica la aplicación que deseas cerrar.")
    coincidencias = []
    for proceso in psutil.process_iter(["pid", "name"]):
        nombre_proceso = str(proceso.info.get("name") or "").lower()
        if objetivo in nombre_proceso or objetivo in nombre_proceso.replace(".exe", ""):
            coincidencias.append(proceso)
    if not coincidencias:
        return _texto_resultado(False, f"No encontré una aplicación abierta llamada {nombre}.")
    cerrados = 0
    for proceso in coincidencias:
        try:
            proceso.terminate()
            proceso.wait(timeout=3)
            cerrados += 1
        except Exception:
            pass
    if cerrados:
        return _texto_resultado(True, f"Cerré {cerrados} proceso(s) de {nombre}.")
    return _texto_resultado(False, f"No pude cerrar {nombre}.")


def ajustar_volumen(pasos=1, direccion="subir"):
    if not plataforma.ES_WIN:
        return _texto_resultado(False, "El control de volumen está disponible solo en Windows.")
    try:
        from pycaw.pycaw import AudioUtilities
        devices = AudioUtilities.GetSpeakers()
        interfaz = devices.EndpointVolume
        actual = float(interfaz.GetMasterVolumeLevelScalar())
        nuevo = max(0.0, min(1.0, actual + (0.05 * pasos if direccion == "subir" else -0.05 * pasos)))
        interfaz.SetMasterVolumeLevelScalar(nuevo, None)
        return _texto_resultado(True, f"Volumen ajustado al {round(nuevo * 100)}%.", {"porcentaje": round(nuevo * 100)})
    except Exception as error:
        return _texto_resultado(False, f"No pude ajustar el volumen: {error}")


def buscar_internet(consulta):
    termino = str(consulta or "").strip()
    if not termino:
        return _texto_resultado(False, "Indica qué quieres buscar.")
    url = "https://www.google.com/search?q=" + quote_plus(termino)
    try:
        webbrowser.open(url)
        return _texto_resultado(True, f"Búsqueda abierta en el navegador: {termino}.", {"url": url})
    except Exception as error:
        return _texto_resultado(False, f"No pude abrir la búsqueda: {error}")


def capturar_pantalla(ruta=None):
    try:
        from PIL import ImageGrab
    except ImportError:
        return _texto_resultado(False, "Falta Pillow para capturar la pantalla.")
    destino = Path(ruta) if ruta else Path.home() / "Pictures" / "GEMMA_OS" / "captura.png"
    destino.parent.mkdir(parents=True, exist_ok=True)
    try:
        imagen = ImageGrab.grab()
        imagen.save(destino)
        return _texto_resultado(True, f"Captura creada: {destino}.", {"ruta": str(destino)})
    except Exception as error:
        return _texto_resultado(False, f"No pude capturar la pantalla: {error}")


def leer_pantalla(ruta=None):
    captura = capturar_pantalla(ruta)
    if not captura["ok"]:
        return captura
    ruta_imagen = captura["datos"]["ruta"]
    try:
        import adjuntos
        texto = adjuntos._ocr_imagen(ruta_imagen)
    except Exception as error:
        texto = ""
        return _texto_resultado(False, f"No pude leer el texto de la pantalla: {error}", {"ruta": ruta_imagen})
    if not texto.strip():
        return _texto_resultado(True, "La pantalla fue capturada, pero no contiene texto OCR detectable.", {"ruta": ruta_imagen})
    return _texto_resultado(True, "Texto leído de la pantalla.", {"ruta": ruta_imagen, "texto": texto[:12000]})


def crear_word(ruta, titulo, contenido):
    try:
        from docx import Document
    except ImportError:
        return _texto_resultado(False, "Falta python-docx.")
    destino = Path(os.path.abspath(os.path.expanduser(str(ruta))))
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.suffix.lower() != ".docx":
        destino = destino.with_suffix(".docx")
    try:
        documento = Document()
        documento.add_heading(str(titulo or "Documento"), level=1)
        for bloque in str(contenido or "").split("\n\n"):
            if bloque.strip():
                documento.add_paragraph(bloque.strip())
        documento.save(destino)
        return _texto_resultado(True, f"Documento Word creado: {destino}.", {"ruta": str(destino)})
    except Exception as error:
        return _texto_resultado(False, f"No pude crear el documento Word: {error}")


def crear_excel(ruta, hojas):
    try:
        from openpyxl import Workbook
    except ImportError:
        return _texto_resultado(False, "Falta openpyxl.")
    destino = Path(os.path.abspath(os.path.expanduser(str(ruta))))
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.suffix.lower() != ".xlsx":
        destino = destino.with_suffix(".xlsx")
    try:
        libro = Workbook()
        libro.remove(libro.active)
        hojas = hojas if isinstance(hojas, dict) and hojas else {"Datos": [["Dato"]]}
        for nombre, filas in hojas.items():
            hoja = libro.create_sheet(str(nombre)[:31] or "Datos")
            if isinstance(filas, list):
                for fila in filas:
                    hoja.append(list(fila) if isinstance(fila, list) else [fila])
        libro.save(destino)
        return _texto_resultado(True, f"Libro Excel creado: {destino}.", {"ruta": str(destino)})
    except Exception as error:
        return _texto_resultado(False, f"No pude crear el libro Excel: {error}")


def generar_imagen(ruta, prompt, ancho=1024, alto=1024):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return _texto_resultado(False, "Falta Pillow.")
    destino = Path(os.path.abspath(os.path.expanduser(str(ruta))))
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        destino = destino.with_suffix(".png")
    ancho = max(256, min(2048, int(ancho)))
    alto = max(256, min(2048, int(alto)))
    semilla = sum(ord(caracter) * (indice + 1) for indice, caracter in enumerate(str(prompt)))
    imagen = Image.new("RGB", (ancho, alto), (7, 14, 30))
    dibujo = ImageDraw.Draw(imagen)
    for indice in range(12):
        x1 = ((semilla * (indice + 3)) % (ancho + 1)) - ancho // 5
        y1 = ((semilla * (indice + 7)) % (alto + 1)) - alto // 5
        x2 = x1 + ancho // 3
        y2 = y1 + alto // 3
        tono = 80 + ((semilla + indice * 29) % 120)
        dibujo.ellipse((x1, y1, x2, y2), outline=(56, 189, 248), width=max(2, ancho // 180), fill=(tono // 4, tono // 3, tono))
    try:
        imagen.save(destino)
        return _texto_resultado(True, f"Imagen local generada: {destino}.", {"ruta": str(destino)})
    except Exception as error:
        return _texto_resultado(False, f"No pude generar la imagen: {error}")

