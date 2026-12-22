from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "gemma_ui.html"


def test_cabecera_profesional_tiene_marca_navegacion_y_acciones():
    texto = HTML.read_text(encoding="utf-8")
    assert 'id="appHeader"' in texto
    assert 'class="app-brand"' in texto
    assert 'id="tabsNav"' in texto
    assert 'class="app-actions"' in texto
    assert "Asistente personal · escritorio local" in texto


def test_estilos_responsivos_de_cabecera_presentes():
    texto = HTML.read_text(encoding="utf-8")
    assert "grid-template-columns: minmax(210px, 0.75fr)" in texto
    assert "@media (max-width: 900px)" in texto


def test_alienbot_es_la_identidad_visual_superior():
    texto = HTML.read_text(encoding="utf-8")
    assert "<title>AlienBot</title>" in texto
    assert 'src="assets/aienbot.png"' in texto
    assert 'class="aienbot-presence"' in texto
    assert "<span>AlienBot</span>" in texto


def test_pantalla_principal_redisenada_tiene_chat_y_estado_compacto():
    texto = HTML.read_text(encoding="utf-8")
    assert 'id="view-asistente" class="assistant-workspace' in texto
    assert 'id="kpiRow" class="assistant-status-rail' in texto
    assert 'id="actividadBox"' not in texto
    assert 'id="chatFeed" class="assistant-chat' in texto
    assert "Hola, ¿cómo te puedo ayudar?" in texto


def test_consulta_escritura_es_punto_de_entrada_principal():
    texto = HTML.read_text(encoding="utf-8")
    assert 'aria-label="Consulta, pregunta web o comando directo"' in texto
    assert "buscar información en la web" in texto


def test_nucleo_jarvis_tiene_estados_y_respuesta_al_audio():
    texto = HTML.read_text(encoding="utf-8")
    assert 'id="jarvisCore"' in texto
    assert 'class="jarvis-core"' in texto
    assert "iniciarAnalizadorMic" in texto
    assert "data-state=\"listening\"" in texto or "listening:" in texto
    assert "responding" in texto


def test_nucleo_jarvis_tiene_profundidad_3d_y_compacto_flotante():
    texto = HTML.read_text(encoding="utf-8")
    assert "preserve-3d" in texto
    assert "jarvis-orbit-3d" in texto
    assert 'id="compactCore"' in texto
    assert 'id="compactJarvisCore"' in texto


def test_nucleo_tiene_icono_y_estado_en_anillo_verde():
    texto = HTML.read_text(encoding="utf-8")
    assert 'class="jarvis-core-icon"' in texto
    assert 'src="assets/aienbot.png"' in texto
    assert 'class="jarvis-status-ring"' in texto
    assert "data-jarvis-text" in texto
    assert "stroke: rgba(94, 234, 212" in texto


def test_carrusel_eliminado_y_motor_en_ajustes():
    texto = HTML.read_text(encoding="utf-8")
    assert 'id="carouselCounter"' not in texto
    assert 'id="carouselDashes"' not in texto
    assert 'id="compactEngineCycleBtn"' not in texto
    assert "←/→ Motor" not in texto
    assert 'id="aiEngineSelect"' in texto
    assert 'Motor de inteligencia artificial' in texto


def test_pestana_procesos_eliminada_de_la_navegacion():
    texto = HTML.read_text(encoding="utf-8")
    assert 'data-tab="procesos"' not in texto
    assert 'id="processCountBadge"' not in texto


def test_seccion_consultas_reemplazada_por_reloj_sistema():
    texto = HTML.read_text(encoding="utf-8")
    assert "Consultas · 7 días" not in texto
    assert 'id="kpiHora"' in texto
    assert 'id="kpiFecha"' in texto
    assert "Hora del sistema" in texto
    assert "function actualizarRelojSistema()" in texto
    assert "setInterval(actualizarRelojSistema, 1000)" in texto


def test_tarjeta_procesos_reemplazada_por_ram():
    texto = HTML.read_text(encoding="utf-8")
    assert 'id="kpiRamUsada"' in texto
    assert 'id="kpiRamDisponible"' in texto
    assert "RAM AlienBot" in texto
    assert 'id="kpiProcesos"' not in texto
    assert "ram_usada_mb" in texto or "ram_usada_mb" in (ROOT / "ui_html.py").read_text(encoding="utf-8")
    assert "ram_disponible_mb" in texto or "ram_disponible_mb" in (ROOT / "ui_html.py").read_text(encoding="utf-8")


def test_tarjeta_portal_reemplazada_por_clima():
    texto = HTML.read_text(encoding="utf-8")
    assert 'id="kpiClima"' in texto
    assert 'id="kpiClimaLugar"' in texto
    assert "Predicción del tiempo" in texto
    assert "navigator.geolocation" in texto
    assert "api.open-meteo.com" in texto
    assert "Portal Rama Judicial" not in texto
    assert 'id="kpiPortal"' not in texto


def test_tarjeta_motor_reemplazada_por_estado_escucha_conexion():
    texto = HTML.read_text(encoding="utf-8")
    assert "Estado de AlienBot" in texto
    assert 'id="kpiEscucha"' in texto
    assert 'id="kpiConexion"' in texto
    assert "Escuchando" in texto
    assert "Mute" in texto
    assert "Conectado a nube" in texto
    assert "Conectado local" in texto
    assert 'id="kpiMotor"' not in texto


def test_identidad_alienbot_en_instrucciones_y_respuesta():
    avatar = (ROOT / "avatar.py").read_text(encoding="utf-8")
    motor = (ROOT / "motor.py").read_text(encoding="utf-8")
    assert "Tu nombre oficial es AlienBot" in avatar
    assert "Soy AlienBot" in avatar
    assert "Tu nombre oficial es AlienBot" in motor


def test_nuevo_radicado_reemplazado_por_historial():
    texto = HTML.read_text(encoding="utf-8")
    assert 'data-tab="historial"' in texto
    assert 'id="view-historial"' in texto
    assert "Historial de conversaciones" in texto
    assert 'id="clearHistoryBtn"' in texto
    assert "Limpiar y eliminar historial" in texto
    assert 'id="historyList"' in texto
    assert "Nuevo Radicado" not in texto
    assert 'data-tab="nuevo"' not in texto


def test_botones_historial_modelo_api_eliminados():
    texto = HTML.read_text(encoding="utf-8")
    assert 'id="btnHistorial"' not in texto
    assert 'id="btnModeloAgy"' not in texto
    assert 'id="btnApi"' not in texto
    assert 'send({ a: \'agy_modelos\' })' not in texto
