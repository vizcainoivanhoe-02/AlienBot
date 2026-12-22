import ui_html


class _ComboFake:
    def __init__(self):
        self._data = "mic"

    def currentData(self):
        return self._data

    def findData(self, valor):
        return 0 if valor == "mic" else -1

    def currentIndex(self):
        return 0

    def setCurrentIndex(self, indice):
        pass


class _MicFake:
    def isChecked(self):
        return False


class _VentanaFake:
    def __init__(self):
        self.system_mode = _ComboFake()
        self.mic_button = _MicFake()
        self.llamadas = []

    def _call(self, nombre, valor=None):
        self.llamadas.append((nombre, valor))


def test_control_detener_microfono_llama_callback_siempre():
    ventana = _VentanaFake()
    ui_html.HtmlAvatarWindow._control(ventana, "listen_stop")
    assert ventana.llamadas == [("listen", "mic")]


def test_control_iniciar_microfono_cambia_modo_y_llama_callback():
    ventana = _VentanaFake()
    ui_html.HtmlAvatarWindow._control(ventana, "listen_start", {"modo": "ambos"})
    assert ventana.llamadas == [("listen", "ambos")]
