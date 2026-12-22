from pathlib import Path

import windows_acciones
import acciones_ia


def test_cerrar_aplicacion_pide_confirmacion():
    resultado = windows_acciones.cerrar_aplicacion("notepad")
    assert not resultado["ok"]
    assert "confirmación" in resultado["mensaje"].lower()


def test_crear_documentos(tmp_path):
    docx = tmp_path / "prueba.docx"
    resultado_word = windows_acciones.crear_word(str(docx), "Prueba", "Contenido de prueba")
    assert resultado_word["ok"]
    assert docx.exists()

    xlsx = tmp_path / "prueba.xlsx"
    resultado_excel = windows_acciones.crear_excel(str(xlsx), {"Resumen": [["Nombre", "Valor"], ["A", 1]]})
    assert resultado_excel["ok"]
    assert xlsx.exists()


def test_generar_imagen_local(tmp_path):
    png = tmp_path / "alien.png"
    resultado = windows_acciones.generar_imagen(str(png), "estación espacial alienígena")
    assert resultado["ok"]
    assert png.exists()


def test_extraer_y_despachar_accion_windows(monkeypatch):
    respuesta = r"""
Abriré la carpeta.
<gemma_windows_actions>
[
  {"accion":"abrir_carpeta","ruta":"C:\\Users\\Public\\Documents"}
]
</gemma_windows_actions>
"""
    limpio, acciones, errores = acciones_ia.extraer_acciones_windows(respuesta)
    assert not errores
    assert acciones[0]["accion"] == "abrir_carpeta"
    assert "Abriré la carpeta" in limpio

    llamadas = []
    monkeypatch.setattr(
        windows_acciones,
        "abrir_carpeta",
        lambda ruta: llamadas.append(ruta) or {"ok": True, "mensaje": "Carpeta abierta.", "datos": {}},
    )
    lineas = acciones_ia.ejecutar_acciones_windows(acciones)
    assert llamadas == ["C:\\Users\\Public\\Documents"]
    assert lineas[0].startswith("✔")
