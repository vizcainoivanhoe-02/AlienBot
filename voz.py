import re
import json
import os

import adjuntos
import plataforma

# Guarda si el usuario quiere que el asistente SIEMPRE responda en voz alta
ARCHIVO = plataforma.ruta_estado(".estado_voz")
_estado = {"on": None}
CONFIG_ARCHIVO = plataforma.ruta_estado(".voz_config.json")
PERFILES = {
    "natural": {"pitch": 0, "rate": 0, "volume": 100},
    "calida": {"pitch": -2, "rate": -4, "volume": 96},
    "robotica": {"pitch": -10, "rate": -8, "volume": 92},
    "alien": {"pitch": 8, "rate": -12, "volume": 88},
}
CONFIG_DEFECTO = {
    "perfil": "natural",
    "pitch": 0,
    "rate": 0,
    "volume": 100,
    "voice": "es-CO-SalomeNeural",
}


def configuracion():
    try:
        with open(CONFIG_ARCHIVO, encoding="utf-8") as f:
            datos = json.load(f)
        if not isinstance(datos, dict):
            datos = {}
    except Exception:
        datos = {}
    config = dict(CONFIG_DEFECTO)
    config.update(datos)
    config["pitch"] = max(-20, min(20, int(config.get("pitch", 0))))
    config["rate"] = max(-30, min(30, int(config.get("rate", 0))))
    config["volume"] = max(0, min(100, int(config.get("volume", 100))))
    if config["perfil"] not in PERFILES:
        config["perfil"] = "natural"
    if not str(config.get("voice") or "").strip():
        config["voice"] = CONFIG_DEFECTO["voice"]
    return config


def guardar_configuracion(datos):
    config = dict(configuracion())
    if not isinstance(datos, dict):
        datos = {}
    for clave in ("perfil", "pitch", "rate", "volume", "voice"):
        if clave in datos:
            config[clave] = datos[clave]
    if config["perfil"] in PERFILES:
        perfil = PERFILES[config["perfil"]]
        if datos.get("perfil") and not any(clave in datos for clave in ("pitch", "rate", "volume")):
            config.update(perfil)
    config = configuracion_preparada(config)
    try:
        temporal = CONFIG_ARCHIVO + ".tmp"
        with open(temporal, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        os.replace(temporal, CONFIG_ARCHIVO)
    except Exception:
        pass
    return config


def configuracion_preparada(config):
    prepared = dict(CONFIG_DEFECTO)
    prepared.update(config)
    prepared["pitch"] = max(-20, min(20, int(prepared.get("pitch", 0))))
    prepared["rate"] = max(-30, min(30, int(prepared.get("rate", 0))))
    prepared["volume"] = max(0, min(100, int(prepared.get("volume", 100))))
    if prepared["perfil"] not in PERFILES:
        prepared["perfil"] = "natural"
    prepared["voice"] = str(prepared.get("voice") or CONFIG_DEFECTO["voice"]).strip()
    return prepared


def argumentos_edge_tts():
    config = configuracion()
    rate = "+%d%%" % config["rate"] if config["rate"] >= 0 else "-%d%%" % abs(config["rate"])
    pitch = "+%dHz" % config["pitch"] if config["pitch"] >= 0 else "-%dHz" % abs(config["pitch"])
    volume = "+%d%%" % (config["volume"] - 100) if config["volume"] >= 100 else "-%d%%" % (100 - config["volume"])
    return config, ["--voice", config["voice"], "--rate", rate, "--pitch", pitch, "--volume", volume]


def activa():
    if _estado["on"] is None:
        try:
            with open(ARCHIVO, encoding="utf-8") as f:
                _estado["on"] = f.read().strip() == "on"
        except Exception:
            _estado["on"] = False
    return _estado["on"]


def alternar():
    _estado["on"] = not activa()
    try:
        with open(ARCHIVO, "w", encoding="utf-8") as f:
            f.write("on" if _estado["on"] else "off")
    except Exception:
        pass
    return _estado["on"]


def js_estado():
    return "if (window.vozEstado) window.vozEstado(" + ("true" if activa() else "false") + ");"


# Boton "Voz" (debajo del microfono)
JS_VOZ = r"""
(function () {
  const css = document.createElement("style");
  css.textContent =
    "#voz{position:fixed;top:54px;right:8px;height:30px;padding:0 12px;border:0;" +
    "border-radius:15px;outline:0;cursor:pointer;font:600 12px Segoe UI,Arial,sans-serif;" +
    "background:rgba(255,255,255,.95);color:#2a2540;box-shadow:0 4px 14px rgba(0,0,0,.25)}" +
    "#voz.on{background:#7a56e0;color:#fff}";
  document.head.appendChild(css);
  const b = document.createElement("button");
  b.id = "voz";
  b.textContent = "🔊 Voz: off";
  b.title = "Responder siempre en voz alta";
  b.addEventListener("click", function () {
    console.log("__VOZ__");
    const e = document.getElementById("entrada");
    if (e) e.focus();
  });
  document.body.appendChild(b);
  window.vozEstado = function (on) {
    b.textContent = on ? "🔊 Voz: ON" : "🔊 Voz: off";
    b.classList.toggle("on", on);
  };
})();
"""

_TIEMPO = re.compile(
    r"[\[\(]?\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?"
    r"(?:\s*(?:-|–|>|-->)\s*\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?)?[\]\)]?"
)
_ETIQUETA = re.compile(r"^(micr[oó]fono|mic|sistema|usuario|yo|speaker\s*\d*)\s*:\s*", re.I)
_CABECERA = re.compile(r"^(transcripci[oó]n|fecha|fuente|modo|archivo|duraci[oó]n)\b.{0,70}$", re.I)


def limpiar(texto):
    # Deja solo lo que se dijo: quita cabeceras, marcas de tiempo y etiquetas
    partes = []
    for linea in (texto or "").splitlines():
        s = linea.strip()
        if not s or s.startswith("#") or set(s) <= set("-=_* "):
            continue
        if _CABECERA.match(s):
            continue
        s = _TIEMPO.sub("", s).strip()
        s = _ETIQUETA.sub("", s).strip()
        if s:
            partes.append(s)
    return " ".join(partes).strip()


def leer_transcripcion(ruta):
    try:
        if ruta.lower().endswith(".docx"):
            texto = adjuntos.texto_docx(ruta)
        else:
            with open(ruta, encoding="utf-8", errors="ignore") as f:
                texto = f.read()
    except Exception:
        return ""
    return limpiar(texto)
