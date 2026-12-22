import json
import os
from urllib.parse import urlparse

import plataforma


ARCHIVO = plataforma.ruta_estado(".fuentes_informacion.json")

DEFAULTS = {
    "noticias": "https://news.google.com/rss",
    "clima": "https://api.open-meteo.com",
}


def cargar():
    datos = {}
    try:
        with open(ARCHIVO, encoding="utf-8") as archivo:
            carga = json.load(archivo)
        if isinstance(carga, dict):
            datos = carga
    except (OSError, ValueError):
        pass
    configuracion = dict(DEFAULTS)
    configuracion.update({
        clave: str(datos.get(clave, valor)).strip()
        for clave, valor in DEFAULTS.items()
    })
    return configuracion


def guardar(datos):
    datos = datos if isinstance(datos, dict) else {}
    errores = []
    salida = {}
    for clave, defecto in DEFAULTS.items():
        url = str(datos.get(clave, defecto)).strip()
        if not url:
            url = defecto
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            errores.append(f"{clave}: URL inválida")
            url = defecto
        salida[clave] = url
    if not errores:
        temporal = ARCHIVO + ".tmp"
        try:
            os.makedirs(os.path.dirname(ARCHIVO), exist_ok=True)
            with open(temporal, "w", encoding="utf-8") as archivo:
                json.dump(salida, archivo, ensure_ascii=False, indent=2)
            os.replace(temporal, ARCHIVO)
        except OSError as error:
            errores.append(f"No pude guardar la configuración: {error}")
    return {"ok": not errores, "datos": salida, "errores": errores}
