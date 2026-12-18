"""Estados da UI (A95): carregando, vazio e erro.

O comportamento no navegador é exercitado por scripts/visual_regression.py
(job console-check do CI: carregando sai no render, filtro vazio mostra
"Nenhum município…" e dados bloqueados mostram "Erro ao carregar…").
Aqui o contrato estático que sustenta esses estados fica travado.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def test_estado_carregando_no_html_e_removido_no_render():
    html = (DOCS / "index.html").read_text(encoding="utf-8")
    assert 'id="carregando"' in html
    assert "Carregando os dados do dashboard" in html
    assert 'aria-busy="true"' in html
    app = (DOCS / "app.js").read_text(encoding="utf-8")
    assert "estadoCarregando.remove()" in app


def test_estado_vazio_municipios_com_proxima_acao():
    app = (DOCS / "app.js").read_text(encoding="utf-8")
    assert "Nenhum município nesta região" in app
    assert 'Escolha outra região ou "todas"' in app


def test_estado_erro_dados_ausentes_com_recuperacao():
    app = (DOCS / "app.js").read_text(encoding="utf-8")
    assert "Erro ao carregar os dados do dashboard" in app
    assert "Recarregue a página" in app


def test_visual_regression_exercita_estados_no_navegador():
    script = (ROOT / "scripts" / "visual_regression.py").read_text(encoding="utf-8")
    for trecho in (
        "desktop",
        "tablet",
        "mobile",
        "screenshot",
        "baseline",
        "Nenhum município",
        "Erro ao carregar",
        "carregando",
    ):
        assert trecho in script, trecho
