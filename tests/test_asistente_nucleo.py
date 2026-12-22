import asistente_nucleo
import enrutador_intenciones


def test_clasifica_acciones_windows():
    assert asistente_nucleo.clasificar("sube el volumen") == "ajustar_volumen"
    assert asistente_nucleo.clasificar("abre el explorador") == "abrir_carpeta"
    assert asistente_nucleo.clasificar("busca en internet noticias de Colombia") == "buscar_internet"
    assert asistente_nucleo.clasificar("lee la pantalla") == "leer_pantalla"


def test_planifica_cierre_de_aplicacion():
    plan = asistente_nucleo.planificar("cierra Chrome")
    assert plan["accion"] == "cerrar_aplicacion"
    assert plan["nombre"] == "chrome"
    assert plan["confirmar"] is True


def test_planifica_carpeta_usuario():
    plan = asistente_nucleo.planificar("abre la carpeta Descargas")
    assert plan["accion"] == "abrir_carpeta"
    assert "Downloads" in plan["ruta"]


def test_enrutador_dirige_control_windows():
    assert enrutador_intenciones.clasificar_intencion("abre el explorador") == "asistente_nucleo"
    assert enrutador_intenciones.clasificar_intencion("sube el volumen") == "asistente_nucleo"
