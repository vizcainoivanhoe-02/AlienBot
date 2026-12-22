import voz


def test_perfil_robotico_aplica_valores_tts(monkeypatch, tmp_path):
    archivo = tmp_path / ".voz_config.json"
    monkeypatch.setattr(voz, "CONFIG_ARCHIVO", str(archivo))

    config = voz.guardar_configuracion({"perfil": "robotica"})

    assert config["pitch"] == -10
    assert config["rate"] == -8
    assert config["volume"] == 92
    assert voz.argumentos_edge_tts()[1] == [
        "--voice",
        "es-CO-SalomeNeural",
        "--rate",
        "-8%",
        "--pitch",
        "-10Hz",
        "--volume",
        "-8%",
    ]


def test_limites_de_tono_y_velocidad(monkeypatch, tmp_path):
    archivo = tmp_path / ".voz_config.json"
    monkeypatch.setattr(voz, "CONFIG_ARCHIVO", str(archivo))

    config = voz.guardar_configuracion({"perfil": "natural", "pitch": 50, "rate": -80, "volume": 180})

    assert config["pitch"] == 20
    assert config["rate"] == -30
    assert config["volume"] == 100
