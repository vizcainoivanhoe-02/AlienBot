import re
import unicodedata
from pathlib import Path

import windows_acciones


ACCIONES = {
    "abrir_aplicacion",
    "cerrar_aplicacion",
    "abrir_carpeta",
    "abrir_archivo",
    "buscar_internet",
    "ajustar_volumen",
    "capturar_pantalla",
    "leer_pantalla",
    "crear_word",
    "crear_excel",
    "generar_imagen",
}


def normalizar(texto):
    normal = unicodedata.normalize("NFD", str(texto or "").casefold())
    normal = "".join(caracter for caracter in normal if unicodedata.category(caracter) != "Mn")
    return re.sub(r"\s+", " ", normal).strip()


def _resultado(ok, mensaje, datos=None):
    return {"ok": bool(ok), "mensaje": str(mensaje), "datos": datos or {}}


def clasificar(texto):
    consulta = normalizar(texto)
    if re.search(r"\b(?:abre|abrir|inicia|iniciar|ejecuta|ejecutar)\b", consulta):
        if re.search(r"\b(?:carpeta|explorador|archivos)\b", consulta):
            return "abrir_carpeta"
        return "abrir_aplicacion"
    if re.search(r"\b(?:cierra|cerrar|termina|detener)\b", consulta):
        return "cerrar_aplicacion"
    if re.search(r"\b(?:sube|subir|baja|bajar|aumenta|disminuye)\b.*\b(?:volumen|audio|sonido)\b", consulta):
        return "ajustar_volumen"
    if re.search(r"\b(?:lee|leer|dime|describe|analiza)\b.*\bpantalla\b", consulta):
        return "leer_pantalla"
    if re.search(r"\bcaptura\b.*\bpantalla\b|\bpantalla\b.*\bcaptura\b", consulta):
        return "capturar_pantalla"
    if re.search(r"\b(?:busca|buscar|investiga|investigar)\b.*\b(?:internet|web|google)\b", consulta):
        return "buscar_internet"
    if re.search(r"\b(?:busca|buscar)\b", consulta):
        return "buscar_internet"
    if re.search(r"\b(?:crea|crear|genera|generar)\b.*\b(?:word|documento|docx)\b", consulta):
        return "crear_word"
    if re.search(r"\b(?:crea|crear|genera|generar)\b.*\b(?:excel|hoja|xlsx|tabla)\b", consulta):
        return "crear_excel"
    if re.search(r"\b(?:crea|crear|genera|generar|dibuja|diseña)\b.*\b(?:imagen|dibujo|grafico|arte)\b", consulta):
        return "generar_imagen"
    return ""


def _extraer_aplicacion(texto):
    consulta = normalizar(texto)
    nombres = (
        "explorador", "archivos", "notepad", "bloc de notas",
        "calculadora", "terminal", "powershell", "edge",
        "chrome", "word", "excel", "powerpoint", "vscode", "codigo",
    )
    for nombre in nombres:
        if re.search(r"\b" + re.escape(nombre) + r"\b", consulta):
            return nombre
    coincidencia = re.search(r"\b(?:abre|abrir|inicia|iniciar|ejecuta|ejecutar)\s+(.+)$", consulta)
    if coincidencia:
        candidato = coincidencia.group(1).strip()
        if candidato and len(candidato) <= 60:
            return candidato
    return ""


def _extraer_carpeta(texto):
    consulta = str(texto or "").strip()
    ruta = re.search(r"([A-Za-z]:[\\/][^\n]+|(?:~|\\\\)[^\\n]+)", consulta)
    if ruta:
        return ruta.group(1).strip()
    consulta_normal = normalizar(consulta)
    if "documentos" in consulta_normal:
        return "Documentos"
    if "descargas" in consulta_normal:
        return "Descargas"
    if "imágenes" in consulta_normal or "imagenes" in consulta_normal:
        return "Imágenes"
    if "escritorio" in consulta_normal:
        return "Desktop"
    return ""


def _ruta_usuario(carpeta):
    base = Path.home()
    return str(base / carpeta)


def _extraer_consulta_busqueda(texto):
    consulta = str(texto or "").strip()
    coincidencia = re.search(
        r"\b(?:busca|buscar|investiga|investigar)\b(?:\s+(?:en\s+(?:internet|la\s+web|google)))?"
        r"\s*:?\s*(.+)$",
        consulta,
        re.I,
    )
    return coincidencia.group(1).strip() if coincidencia else consulta


def planificar(texto):
    accion = clasificar(texto)
    if not accion:
        return None
    consulta = str(texto or "").strip()
    if accion == "abrir_aplicacion":
        nombre = _extraer_aplicacion(consulta)
        if not nombre:
            return None
        return {"accion": accion, "nombre": nombre}
    if accion == "cerrar_aplicacion":
        nombre = _extraer_aplicacion(consulta)
        if not nombre:
            return None
        return {"accion": accion, "nombre": nombre, "confirmar": True}
    if accion == "abrir_carpeta":
        carpeta = _extraer_carpeta(consulta)
        if carpeta == "Documentos":
            carpeta = _ruta_usuario("Documents")
        elif carpeta == "Descargas":
            carpeta = _ruta_usuario("Downloads")
        elif carpeta == "Desktop":
            carpeta = _ruta_usuario("Desktop")
        elif carpeta == "Imágenes":
            carpeta = _ruta_usuario("Pictures")
        return {"accion": accion, "ruta": str(carpeta or "")}
    if accion == "buscar_internet":
        consulta_busqueda = _extraer_consulta_busqueda(consulta)
        if not consulta_busqueda:
            return None
        return {"accion": accion, "consulta": consulta_busqueda}
    if accion == "ajustar_volumen":
        direccion = "bajar" if re.search(r"\b(?:baja|bajar|disminuye|disminuir)\b", normalizar(consulta)) else "subir"
        coincidencia = re.search(r"\b(\d{1,3})\s*(?:por\s*ciento|%)\b", consulta)
        pasos = 1
        if coincidencia:
            porcentaje = max(1, min(100, int(coincidencia.group(1))))
            pasos = max(1, round(porcentaje / 5))
        return {"accion": accion, "direccion": direccion, "pasos": pasos}
    if accion in ("capturar_pantalla", "leer_pantalla"):
        return {"accion": accion}
    if accion == "crear_word":
        return {
            "accion": accion,
            "ruta": str(Path.home() / "Documents" / "GEMMA-documento.docx"),
            "titulo": "Documento generado por AlienBot",
            "contenido": consulta,
        }
    if accion == "crear_excel":
        return {
            "accion": accion,
            "ruta": str(Path.home() / "Documents" / "GEMMA-hoja.xlsx"),
            "hojas": {"Datos": [["Solicitud"], [consulta]]},
        }
    if accion == "generar_imagen":
        return {
            "accion": accion,
            "ruta": str(Path.home() / "Pictures" / "AlienBot-imagen.png"),
            "prompt": consulta,
            "ancho": 1024,
            "alto": 1024,
        }
    return None


def ejecutar(texto, confirmar_sensibles=True):
    accion = planificar(texto)
    if accion is None:
        return _resultado(False, "No pude determinar la acción solicitada.")
    if accion["accion"] == "cerrar_aplicacion" and not confirmar_sensibles:
        accion["confirmar"] = False
    try:
        nombre = accion["accion"]
        if nombre == "abrir_aplicacion":
            resultado = windows_acciones.abrir_aplicacion(accion["nombre"])
        elif nombre == "cerrar_aplicacion":
            resultado = windows_acciones.cerrar_aplicacion(
                accion["nombre"], accion.get("confirmar", False)
            )
        elif nombre == "abrir_carpeta":
            resultado = windows_acciones.abrir_carpeta(accion["ruta"])
        elif nombre == "buscar_internet":
            resultado = windows_acciones.buscar_internet(accion["consulta"])
        elif nombre == "ajustar_volumen":
            resultado = windows_acciones.ajustar_volumen(
                accion["pasos"], accion["direccion"]
            )
        elif nombre == "capturar_pantalla":
            resultado = windows_acciones.capturar_pantalla()
        elif nombre == "leer_pantalla":
            resultado = windows_acciones.leer_pantalla()
        elif nombre == "crear_word":
            resultado = windows_acciones.crear_word(
                accion["ruta"], accion["titulo"], accion["contenido"]
            )
        elif nombre == "crear_excel":
            resultado = windows_acciones.crear_excel(accion["ruta"], accion["hojas"])
        elif nombre == "generar_imagen":
            resultado = windows_acciones.generar_imagen(
                accion["ruta"], accion["prompt"], accion["ancho"], accion["alto"]
            )
        else:
            return _resultado(False, "Acción no registrada.")
        return resultado
    except Exception as error:
        return _resultado(False, f"No pude ejecutar la acción: {error}")
