import json

import motor


def test_ollama_es_un_modo_visible():
    assert "ollama" in motor.MODOS
    assert motor.ETIQUETAS["ollama"] == "Ollama"


def test_modelo_ollama_se_puede_configurar(monkeypatch, tmp_path):
    archivo = tmp_path / ".ollama.json"
    monkeypatch.setattr(motor, "ARCHIVO_CONFIG_OLLAMA", str(archivo))
    monkeypatch.delenv("OLLAMA_MODEL", raising=False)

    assert motor.establecer_modelo_ollama("gemma4:cloud") == "gemma4:cloud"
    assert motor.modelo_ollama() == "gemma4:cloud"
    assert json.loads(archivo.read_text(encoding="utf-8"))["model"] == "gemma4:cloud"


def test_switch_ollama_local_nube(monkeypatch, tmp_path):
    archivo = tmp_path / ".ollama.json"
    monkeypatch.setattr(motor, "ARCHIVO_CONFIG_OLLAMA", str(archivo))
    monkeypatch.delenv("OLLAMA_MODEL", raising=False)

    local = motor.establecer_modo_ollama("local")
    assert local["mode"] == "local"
    assert motor.modo_ollama() == "local"
    assert motor.modelo_ollama() == "gemma4:e2b"

    nube = motor.establecer_modo_ollama("cloud")
    assert nube["mode"] == "cloud"
    assert motor.modo_ollama() == "cloud"
    assert motor.modelo_ollama() == "gemma4:31b"


def test_peticion_ollama_local_usa_modelo(monkeypatch):
    capturas = {}

    class Respuesta:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({"message": {"content": "Hola"}}).encode("utf-8")

    def abrir(req, timeout=None):
        capturas["cuerpo"] = json.loads(req.data.decode("utf-8"))
        capturas["url"] = req.full_url
        capturas["headers"] = dict(req.header_items())
        return Respuesta()

    monkeypatch.setattr(motor.urllib.request, "urlopen", abrir)
    monkeypatch.delenv("OLLAMA_API_KEY", raising=False)

    respuesta = motor._ollama_post({
        "model": "gemma4:e2b",
        "messages": [{"role": "user", "content": "Hola"}],
        "stream": False,
    })

    assert respuesta["message"]["content"] == "Hola"
    assert capturas["cuerpo"]["model"] == "gemma4:e2b"
    assert capturas["url"] == "http://127.0.0.1:11434/api/chat"
