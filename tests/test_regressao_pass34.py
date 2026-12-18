"""Regressões da auditoria 12/12 passadas 3/4 (chuvas-mg-dados, gaps 1-8)."""

import polars as pl
import pytest

from chuvas_mg_dados.build import _neutralizar_formula
from chuvas_mg_dados.charts import grafico_barras, grafico_barras_horizontais
from chuvas_mg_dados.metrics import _gerado_em, _int, calcular_metricas
from chuvas_mg_dados.report import gerar_relatorio
from chuvas_mg_dados.validate import (
    _inteiros_validos,
    validar_cruzado,
    validar_datas_e_chaves,
    validar_enums,
    validar_fontes,
)


def _df(dados: dict) -> pl.DataFrame:
    return pl.DataFrame(dados, schema={k: pl.String for k in dados})


# Gap 1 — contrato completo: datas, duplicados, enums, numéricos, cruzado
def test_datas_de_todos_arquivos_validadas():
    casos = [
        ("municipios_emergencia.csv", {"municipio": ["X"], "data_balanco": ["2026-02-30"]}),
        ("eventos_extremos.csv", {"data": ["lixo"], "local": ["Y"]}),
        ("comparativo_anos.csv", {"data_referencia": ["2027-13-01"]}),
        ("alertas.csv", {"data": [""], "orgao": ["INMET"], "tipo": ["alerta"]}),
        (
            "fontes.csv",
            {"fonte_id": ["f1"], "data_publicacao": ["2026-12-12"], "data_acesso": ["ontem"]},
        ),
    ]
    for nome, dados in casos:
        assert validar_datas_e_chaves(nome, _df(dados)), nome


def test_duplicados_reprovam():
    df = _df(
        {
            "municipio": ["Ubá", "Ubá"],
            "regiao": ["Zona da Mata"] * 2,
            "data_balanco": ["2026-11-18"] * 2,
            "fonte_id": ["f1", "f1"],
        }
    )
    erros = validar_datas_e_chaves("municipios_emergencia.csv", df)
    assert any("duplicada" in e for e in erros)


def test_enums_fechados():
    assert validar_enums("balancos.csv", _df({"precisao": ["chute"]}))
    assert validar_enums("mortes.csv", _df({"regiao": ["Nárnia"]}))
    assert validar_enums("a_verificar.csv", _df({"status": ["TALVEZ"]}))
    assert validar_enums("balancos.csv", _df({"precisao": ["aproximado"]})) == []


def test_numericos_comparativo_e_temporada():
    df = _df({"municipios_emergencia": ["1.5"], "desalojados": ["-3"], "desabrigados": ["10"]})
    erros = _inteiros_validos(
        df,
        "comparativo_anos.csv",
        ["municipios_emergencia", "desalojados", "desabrigados"],
    )
    assert len(erros) == 2
    assert _inteiros_validos(_df({"valor": ["nan"]}), "temporada_anterior.csv", ["valor"])


def test_url_https_de_verdade():
    for url in [
        "https://",
        "https://usuario" + chr(64) + "exemplo.com/x",
        "https://sem-dominio/x",
        "http://exemplo.com",
    ]:
        df = _df({"fonte_id": ["f1"], "url": [url]})
        assert validar_fontes(df, {"f1"}), url
    ok = _df({"fonte_id": ["f1"], "url": ["https://exemplo.com.br/x"]})
    assert validar_fontes(ok, {"f1"}) == []


def test_cruzado_mortes_e_municipios():
    balancos = _df(
        {
            "data_balanco": ["2026-11-18"],
            "municipios_emergencia": ["28"],
            "mortes": ["2"],
            "desalojados": ["1500"],
            "desabrigados": ["93"],
        }
    )
    mortes = _df({"data": ["2026-11-01"] * 3, "municipio": ["A", "B", "C"]})
    municipios = _df({"municipio": ["A"], "data_balanco": ["2026-11-18"]})
    erros = validar_cruzado(
        {"balancos.csv": balancos, "mortes.csv": mortes, "municipios_emergencia.csv": municipios}
    )
    assert any("mortes.csv" in e for e in erros)
    assert any("municipios_emergencia.csv" in e for e in erros)


# Gap 3 — métricas frágeis
def test_int_estrito_e_gerado_derivado():
    assert _int("42") == 42 and _int(None) is None
    for ruim in ["1.5", "nan", "inf", "abc"]:
        with pytest.raises(ValueError):
            _int(ruim)
    fontes = _df({"data_acesso": ["2026-12-12"]})
    assert _gerado_em(fontes) == "2026-12-12"  # manifesto, não digitado no código


def test_metricas_chave_generica_e_datada_derivada():
    m = calcular_metricas()
    assert m["municipios_emergencia_lista"]["data_balanco"] == "2026-11-18"
    assert m["municipios_emergencia_2026_11_18"] == m["municipios_emergencia_lista"]["total"]
    assert m["mortes_total"] == m["ultimo_balanco"]["mortes"]


# Gap 4 — relatório interpola, não digita
def test_relatorio_sem_numero_digitado():
    metricas = calcular_metricas()
    metricas["primeiro_balanco"] = {**metricas["primeiro_balanco"], "municipios_emergencia": 41}
    metricas["municipios_emergencia_lista"] = {
        "data_balanco": "2026-11-18",
        "total": 99,
        "por_regiao": [{"regiao": "Zona da Mata", "municipios": 33}],
    }
    html = gerar_relatorio(metricas)
    assert "41 municípios haviam decretado" in html
    assert "Dos 99 municípios" in html and "responde por 33" in html


# Gap 5 — gráficos validam valor/cor
def test_grafico_rejeita_nan_negativo_e_cor_script():
    for valor in [float("nan"), float("inf"), -5]:
        with pytest.raises(ValueError):
            grafico_barras([{"rotulo": "x", "valor": valor}], "rotulo", "valor")
        with pytest.raises(ValueError):
            grafico_barras_horizontais([{"rotulo": "x", "valor": valor}], "rotulo", "valor")
    with pytest.raises(ValueError):
        grafico_barras(
            [{"rotulo": "x", "valor": 1}], "rotulo", "valor", cor='red"/><script>alert(1)</script>'
        )


# Gap 7 — CSV processado sem fórmula
def test_neutraliza_formula_csv():
    df = pl.DataFrame({"a": ["=2+5", "+cmd", "-cmd", "@cmd", "normal"]})
    saida = _neutralizar_formula(df)["a"].to_list()
    assert saida == ["'=2+5", "'+cmd", "'-cmd", "'@cmd", "normal"]


# Gap 8 — dashboard: favicon (console silencioso) e frame-buster sem throw
def test_dashboard_favicon_e_frame_buster():
    from pathlib import Path

    docs = Path(__file__).resolve().parents[1] / "docs"
    assert (docs / "favicon.svg").exists()
    for nome in ("index.html", "fontes.html", "metodologia.html"):
        assert 'rel="icon" href="favicon.svg"' in (docs / nome).read_text(encoding="utf-8")
    js = (docs / "app.js").read_text(encoding="utf-8")
    assert "throw new Error" not in js
    assert "2026-12-01" not in js  # divergente derivado dos dados
