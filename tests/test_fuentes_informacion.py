import fuentes_informacion


def test_fuentes_por_defecto():
    configuracion = fuentes_informacion.DEFAULTS
    assert configuracion["noticias"].startswith("https://")
    assert configuracion["clima"].startswith("https://")


def test_guardar_fuentes(monkeypatch, tmp_path):
    archivo = tmp_path / ".fuentes_informacion.json"
    monkeypatch.setattr(fuentes_informacion, "ARCHIVO", str(archivo))

    resultado = fuentes_informacion.guardar({
        "noticias": "https://ejemplo.com/rss",
        "clima": "https://weather.example.com",
    })

    assert resultado["ok"]
    assert fuentes_informacion.cargar()["noticias"] == "https://ejemplo.com/rss"
    assert fuentes_informacion.cargar()["clima"] == "https://weather.example.com"


def test_url_invalida_recurre_a_default(monkeypatch, tmp_path):
    archivo = tmp_path / ".fuentes_informacion.json"
    monkeypatch.setattr(fuentes_informacion, "ARCHIVO", str(archivo))

    resultado = fuentes_informacion.guardar({
        "noticias": "javascript:alert(1)",
        "clima": "",
    })

    assert not resultado["ok"]
    assert resultado["datos"]["noticias"] == fuentes_informacion.DEFAULTS["noticias"]
