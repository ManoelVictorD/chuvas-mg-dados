import re
from pathlib import Path

from chuvas_mg_dados.metrics import calcular_metricas
from chuvas_mg_dados.report import gerar_relatorio

ROOT = Path(__file__).resolve().parents[1]


def test_relatorio_sem_script_nem_http():
    html = gerar_relatorio(calcular_metricas())
    assert not re.search(r"<script", html, flags=re.IGNORECASE)
    assert "http://" not in html
    assert "frame-ancestors" not in html
    assert "Content-Security-Policy" in html


def test_relatorio_contem_numeros_das_metricas():
    html = gerar_relatorio(calcular_metricas())
    assert ">70<" in html
    assert "Zona da Mata" in html
    assert "afetados_2026-12-01" in html


def test_relatorio_escapa_payload_xss():
    metricas = calcular_metricas()
    metricas["divergencias"] = [
        {
            "item": "<script>alert(1)</script>",
            "status": "A VERIFICAR",
            "alegacao": "<img src=x onerror=alert(1)>",
        }
    ]
    html = gerar_relatorio(metricas)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html
    assert "<img src=x" not in html
    assert "&lt;img" in html


def test_relatorio_commitado_existe():
    html = (ROOT / "report" / "index.html").read_text(encoding="utf-8")
    assert "Chuvas em MG 2026" in html
