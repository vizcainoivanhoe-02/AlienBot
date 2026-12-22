"""Clasificación determinista de intenciones para el pipeline de GEMMA OS.

Este módulo no importa los interceptores ni realiza E/S. La interfaz de chat y las
pruebas proporcionan las funciones de despacho, así que clasificar una frase es seguro.
"""

import re
import unicodedata


def _normalizar(texto):
    t = unicodedata.normalize("NFD", (texto or "").casefold())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", t).strip()


_RE_ORDEN_CORREO = re.compile(
    r"\b(?:envia|enviar|enviame|envie|manda|mandar|mandame|programa|programar|agenda|agendar|redacta|escribe)"
    r"\s+(?:un|el|este|otro)\s+(?:correo|e-?mail|mail|email)\b"
)
_RE_GRILL = re.compile(r"^\s*(?:/grill-me\b|grill\s*:|interr[oó]game\s*:)", re.I)
_RE_REGLA_NUEVA = re.compile(
    r"\b(?:regla\s+permanente|guarda\s+esta\s+regla|nueva\s+regla|"
    r"recuerda\s+como\s+regla)\s*[:：]",
    re.I,
)
_RE_REGLA_GESTION = re.compile(
    r"\b(?:mis\s+reglas|ver\s+reglas|listar\s+reglas|qué\s+reglas\s+tienes|"
    r"que\s+reglas\s+tienes|(?:eliminar|borrar|desactivar)\s+regla\s+\d+)\b",
    re.I,
)
_RE_GESTION_RADICADOS = re.compile(
    r"\b(?:(?:registra|registrar|agrega|agregar|anade|añade|guarda|guardar|elimina|eliminar|"
    r"borra|borrar|quita|quitar|pausa|pausar|reactiva|reactivar|vigila|vigilar|lista|listar|muestra)\b"
    r".*\b(?:radicados?|expedientes?|procesos?\s+registrados?)\b|"
    r"(?:vigila|vigilar|pausa|pausar|reactiva|reactivar)\s+(?:el\s+)?(?:proceso|expediente|radicado)\b|"
    r"cambia(?:r)?\s+el\s+alias\s+del\s+(?:radicado|proceso|expediente)\b|"
    r"muestra\s+mis\s+radicados\b)",
    re.I,
)
_RE_ACCION = re.compile(
    r"\b(?:redact\w*|elabor\w*|gener\w*|cre\w*|prepar\w*|haz\w*|"
    r"escrib\w*|present\w*|formul\w*|solicit\w*|necesit\w*|quier\w*|radic\w*)\b",
    re.I,
)
_RE_EXPLICACION = re.compile(
    r"^\s*(?:¿?\s*)?(?:que\s+es|que\s+significa|que\s+quiere\s+decir|como\s+funciona|como\s+asi|"
    r"explicame|explica(?:me)?|puedes\s+explicar\w*|me\s+explicas|cuentame|hablame|"
    r"dime\s+que\s+es|dime\s+por\s+que|dime\s+que\s+significa|dime\s+que\s+paso|"
    r"por\s+que|y\s+por\s+que|que\s+dice\s+el\s+articulo|de\s+que\s+trata|"
    r"que\s+(?:error|fallo|problema)|cual\s+(?:fue|es)\s+el\s+(?:error|fallo|problema))\b",
    re.I,
)
_RE_CONSULTA_ERROR_O_DIAGNOSTICO = re.compile(
    r"\b(?:error|errores|fallo|fallos|falla|fallas|problema|problemas|"
    r"revision\s+parcial|consulta\s+no\s+confirmada|incomplet[oa]s?|truncad[oa]s?|"
    r"timeout|503|caid[oa]|no\s+cargo|no\s+funciono|no\s+aparece|por\s+que\s+dice)\b",
    re.I,
)
_RE_ANALISIS_PROCESO = re.compile(
    r"\b(?:explica\w*|cuentame|hablame|de\s+que\s+trata|analiza\w*|"
    r"resume\s+(?:el\s+)?(?:proceso|caso|expediente)|resumen\s+del\s+(?:proceso|caso|expediente)|"
    r"que\s+debo\s+hacer|que\s+sigue\s+en|estrategia|duda\s+sobre|pregunta\s+sobre)\b",
    re.I,
)
_RE_ORDEN_REVISION_RAMA = re.compile(
    r"\b(?:revisa|revisar|verifica|verificar|chequea|chequear|consulta|consultar|"
    r"busca|buscar|actualiza|actualizar|monitorea|monitorear|reanuda|reanudar|retoma|retomar)\b"
    r".*\b(?:rama\s+judicial|la\s+rama|publicaciones(?:\s+procesales)?|"
    r"novedades\s+(?:de|en)\s+(?:la\s+)?rama|"
    r"pendientes\s+de\s+(?:la\s+)?rama|"
    r"(?:estado\s+de\s+)?(?:mis|los|todos\s+los)\s+(?:procesos|expedientes|radicados)|"
    r"(?:el\s+)?(?:proceso|expediente|radicado)\b.*\ben\s+(?:la\s+)?rama\s+judicial)\b"
    r"|\b(?:genera|generar|exporta|exportar|abre|abrir|muestra|muestrame|dame|saca|prepara)\b"
    r".*\b(?:(?:informe|reporte|cuadro|excel)\s+de\s+(?:publicaciones|procesos|mis\s+procesos|los\s+procesos|rama)|"
    r"publicaciones\s+procesales)\b",
    re.I,
)
_RE_REINTENTO_EXPLICITO_RAMA = re.compile(
    r"\b(?:revisa|revisar|verifica|verificar|consulta|consultar|reanuda|reanudar|retoma|retomar)\b"
    r".*\b(?:en\s+vivo|de\s+nuevo|otra\s+vez|forzar|pendientes)\b",
    re.I,
)

_RE_CONTROL_WINDOWS = re.compile(
    r"\b(?:abre|abrir|inicia|iniciar|cierra|cerrar|sube|subir|baja|bajar|"
    r"captura|leer|lee|busca|buscar|crea|crear|genera|generar)\b.*"
    r"\b(?:aplicacion|aplicación|explorador|archivos|carpeta|notepad|"
    r"calculadora|terminal|navegador|chrome|edge|word|excel|powerpoint|"
    r"vscode|codigo|código|volumen|sonido|pantalla|internet|web|imagen|documento)\b"
    r"|^\s*(?:abre|abrir|inicia|iniciar)\s+(?:explorador|carpeta|archivos|notepad|"
    r"bloc de notas|calculadora|terminal|chrome|edge|word|excel)\b",
    re.I,
)

_OBJETOS_MEMORIAL = (
    "memorial", "impulso procesal", "pronto despacho", "demanda", "recurso",
    "contestacion", "sustitucion de poder", "subsanacion",
    "derecho de peticion", "peticion respetuosa", "peticion de informacion",
    "tutela", "accion de tutela",
)
_CLAVES_CONCILIACION = (
    "acta de conciliacion", "acta conciliacion", "audiencia de conciliacion",
    "audiencia conciliacion", "conciliacion extrajudicial", "convocante", "convocado",
)
_CLAVES_TERMINOS = (
    "termino procesal", "terminos procesales", "computo de termino", "computo de terminos",
    "calculo de termino", "calculo de terminos", "control de terminos",
    "vencimiento de terminos", "vencimiento del proceso", "vencimientos del proceso",
    "excel de terminos", "cuadro de terminos",
    "informe de terminos", "reporte de terminos", "mis terminos", "estado de terminos",
    "estado de los terminos", "terminos rama", "plazo procesal",
)
_CLAVES_VIGILANCIA = (
    "estado de los procesos", "estado de mis procesos", "estado del proceso",
    "estado del expediente", "novedades de rama", "novedades en la rama",
    "publicaciones procesales", "publicaciones de rama",
    "que ha pasado con el proceso", "que ha pasado con los procesos",
    "verifica publicaciones", "revisar procesos", "consultar rama judicial",
)

_COMANDOS_ESTRICTOS = {"modo_interrogatorio", "reglas_permanentes"}

_RESPUESTA_SIN_MANEJADOR = {
    "generar_memorial": "No pude procesar el escrito. Indica el trámite y el nombre del cliente o radicado.",
    "conciliacion": "No pude procesar el documento de conciliación. Indica el tipo de documento y las partes.",
    "terminos_rama": "Para revisar el término, indica la fecha de notificación y los días hábiles, o pide el estado de tus términos.",
    "vigilancia_rama": "Para consultar Rama Judicial, indica el nombre del proceso o su radicado.",
    "gestion_radicados": "Indica el número de radicado o alias del proceso.",
    "modo_interrogatorio": "Grill-Me está activo; describe el asunto para iniciar la entrevista.",
    "reglas_permanentes": "No pude procesar el comando de reglas permanentes. Prueba «Mis reglas» o «Regla permanente: ...».",
}


def es_orden_revision_rama(texto):
    """True solo ante una orden explícita de revisar Rama Judicial o generar el informe.

    Nunca dispara ante preguntas sobre errores, fallos, explicaciones o análisis de un proceso.
    """
    original = (texto or "").strip()
    t = _normalizar(original)
    if not t or len(t.split()) < 2:
        return False
    if _RE_EXPLICACION.match(t) or _RE_ANALISIS_PROCESO.search(t):
        return False
    if _RE_CONSULTA_ERROR_O_DIAGNOSTICO.search(t):
        if "?" in original or "¿" in original or not _RE_REINTENTO_EXPLICITO_RAMA.search(t):
            return False
    return bool(_RE_ORDEN_REVISION_RAMA.search(t))


def clasificar_intencion(texto):
    """Devuelve el módulo dueño de la consulta, o None para conversación general."""
    original = (texto or "").strip()
    t = _normalizar(original)
    if not t:
        return None

    # Comandos explícitos de control/configuración
    if _RE_REGLA_NUEVA.search(original) or _RE_REGLA_GESTION.search(t):
        return "reglas_permanentes"
    if _RE_CONTROL_WINDOWS.search(original):
        return "asistente_nucleo"

    # Las preguntas puramente conceptuales o explicativas van al motor IA general
    if _RE_EXPLICACION.match(t):
        return None

    return None


def interceptar_chat(texto, interceptores):
    """Despacha al módulo dueño; si el interceptor cede el turno (None), deja pasar al motor IA."""
    modulo = clasificar_intencion(texto)
    if modulo is None:
        return None
    if interceptores is None:
        return None
    handler = interceptores.get(modulo)
    if handler is None:
        return _RESPUESTA_SIN_MANEJADOR.get(modulo)
    respuesta = handler(texto)
    if respuesta is not None:
        return respuesta
    # Solo comandos explícitos de modo devuelven ayuda si el handler devolvió None;
    # el resto cede el turno al motor general para no secuestrar preguntas jurídicas.
    if modulo in _COMANDOS_ESTRICTOS:
        return _RESPUESTA_SIN_MANEJADOR.get(modulo)
    return None
