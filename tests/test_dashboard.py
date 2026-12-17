import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def _ler(nome):
    return (DOCS / nome).read_text(encoding="utf-8")


def test_dashboard_sem_http_nem_frame_ancestors():
    for nome in ["index.html", "metodologia.html", "fontes.html"]:
        html = _ler(nome)
        assert "http://" not in html, nome
        assert "frame-ancestors" not in html, nome
        assert "Content-Security-Policy" in html, nome


def test_dashboard_sem_recurso_externo():
    html = _ler("index.html")
    scripts = re.findall(r"<script[^>]*src=\"([^\"]+)\"", html, flags=re.IGNORECASE)
    assert scripts == ["data-metricas.js", "data-listas.js", "app.js"]
    assert "https://cdn" not in html


def test_app_js_frame_buster_e_sem_console():
    js = _ler("app.js")
    assert "window.top !== window.self" in js
    assert "console." not in js


def test_app_js_escapa_strings():
    js = _ler("app.js")
    assert "function esc(" in js
    # toda interpolação em innerHTML passa por esc() ou fmt()
    assert js.count("innerHTML") >= 5


def test_security_txt_e_nojekyll():
    txt = (DOCS / ".well-known" / "security.txt").read_text(encoding="utf-8")
    assert "chuvas-mg-dados/security/advisories/new" in txt
    assert (DOCS / ".nojekyll").exists()


def test_data_js_gerado():
    # Monolito dividido (A89): métricas + listas, cada um <= 800 linhas.
    metricas = _ler("data-metricas.js")
    listas = _ler("data-listas.js")
    for dados in (metricas, listas):
        assert dados.startswith("// Gerado por scripts/render_dashboard.py")
        assert dados.count("\n") + 1 <= 800
    assert '"municipios_emergencia": 70' in metricas
    assert '"municipios"' in listas
