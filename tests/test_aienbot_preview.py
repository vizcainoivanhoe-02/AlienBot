from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PREVIEW = ROOT / "aienbot_preview.html"


def test_preview_contiene_identidad_y_zonas_principales():
    html = PREVIEW.read_text(encoding="utf-8")
    assert "<title>AienBot - Vista previa</title>" in html
    assert 'src="assets/aienbot.png"' in html
    assert 'class="header"' in html
    assert 'class="workspace"' in html
    assert 'id="modeSwitch"' in html
    assert 'id="composer"' in html


def test_preview_es_responsiva():
    html = PREVIEW.read_text(encoding="utf-8")
    assert "@media (max-width: 980px)" in html
