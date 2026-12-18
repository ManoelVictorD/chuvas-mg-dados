"""Profundidade (auditoria 13/12): validadores unitários com dado sintético,
gráficos SVG, métricas estritas e relatório — bordas que o dataset real
(íntegro) nunca exercita.
"""

import json
import math

import polars as pl
import pytest

from chuvas_mg_dados import metrics
from chuvas_mg_dados.build import resumo_build
from chuvas_mg_dados.charts import esc, grafico_barras, grafico_barras_horizontais
from chuvas_mg_dados.metrics import _float_finito, _int, salvar_metricas
from chuvas_mg_dados.report import _data_br, _fmt, _lista_municipios, _mm
from chuvas_mg_dados.validate import (
    ErroValidacao,
    carregar_csv,
    validar_balancos,
    validar_chuvas,
    validar_colunas_e_nulos,
    validar_datas_e_chaves,
    validar_enums,
)


def _balancos(**over):
    base = {
        "data_balanco": ["2026-11-01", "2026-11-08"],
        "municipios_emergencia": ["10", "12"],
        "eventos_adversos": ["3", "4"],
        "municipios_com_eventos": ["5", "6"],
        "mortes": ["1", "2"],
        "desalojados": ["100", "120"],
        "desabrigados": ["10", "12"],
        "afetados": ["500", "600"],
        "precisao": ["exato", "exato"],
        "fonte_id": ["f1", "f1"],
    }
    base.update(over)
    return pl.DataFrame(base)


# --- validate: colunas/nulos --------------------------------------------------


def test_coluna_ausente_nula_e_vazia_sao_erros_distintos():
    df = _balancos().drop("precisao")
    assert any("precisao" in e for e in validar_colunas_e_nulos("balancos.csv", df))
    df = _balancos(fonte_id=[None, "f1"])
    assert any("nulo" in e for e in validar_colunas_e_nulos("balancos.csv", df))
    df = _balancos(fonte_id=["   ", "f1"])
    assert any("vazio" in e for e in validar_colunas_e_nulos("balancos.csv", df))
    assert validar_colunas_e_nulos("balancos.csv", _balancos()) == []


def test_carregar_csv_ausente_erro_claro():
    with pytest.raises(ErroValidacao, match="ausente"):
        carregar_csv("nao-existe.csv")


# --- validate: balancos --------------------------------------------------------


def test_balancos_integro_sem_erros():
    assert validar_balancos(_balancos()) == []


@pytest.mark.parametrize(
    "over,trecho",
    [
        ({"data_balanco": ["01/11/2026", "2026-11-08"]}, "inválida"),
        ({"data_balanco": ["2023-12-31", "2026-11-08"]}, "inválida"),  # fora da janela
        ({"data_balanco": ["2027-01-01", "2026-11-08"]}, "inválida"),  # futuro fora da janela
        ({"data_balanco": ["2026-02-30", "2026-11-08"]}, "inválida"),  # data inexistente
        ({"data_balanco": ["2026-11-01", "2026-11-01"]}, "duplicada"),
        ({"mortes": ["2", "1"]}, "não podem diminuir"),
        ({"municipios_emergencia": ["12", "10"]}, "não podem diminuir"),
        ({"afetados": ["-5", "600"]}, "negativo"),
        ({"afetados": ["muitos", "600"]}, "não-inteiro"),
        ({"afetados": ["1.5", "600"]}, "não-inteiro"),
    ],
)
def test_balancos_reprova_dado_ruim(over, trecho):
    erros = validar_balancos(_balancos(**over))
    assert any(trecho in e for e in erros), erros


def test_balancos_opcional_nulo_nao_vira_erro_nem_zero():
    df = _balancos(afetados=[None, "600"])
    assert validar_balancos(df) == []


# --- validate: chuvas / datas / enums ------------------------------------------


def test_chuvas_acumulado_e_normal_invalidos():
    ok = pl.DataFrame({"acumulado_mm": ["120.5"], "normal_mm": ["100"]})
    assert validar_chuvas(ok, "chuvas_mensais.csv") == []
    for acumulado in ("0", "-3", "nan", "inf", "abc"):
        df = pl.DataFrame({"acumulado_mm": [acumulado], "normal_mm": ["100"]})
        assert validar_chuvas(df, "chuvas_mensais.csv"), acumulado
    df = pl.DataFrame({"acumulado_mm": ["10"], "normal_mm": ["0"]})
    assert validar_chuvas(df, "chuvas_mensais.csv")
    sem_normal = pl.DataFrame({"acumulado_mm": ["10"], "normal_mm": [None]})
    assert validar_chuvas(sem_normal, "chuvas_mensais.csv") == []


def test_datas_e_chaves_duplicadas_por_arquivo():
    df = pl.DataFrame({"fonte_id": ["f1", "f1"], "titulo": ["a", "b"]})
    assert any("chave duplicada" in e for e in validar_datas_e_chaves("fontes.csv", df))
    igual = pl.DataFrame({"fonte_id": ["f1", "f1"], "titulo": ["a", "a"]})
    erros = validar_datas_e_chaves("fontes.csv", igual)
    assert any("linha duplicada" in e for e in erros)
    vazio = pl.DataFrame({"fonte_id": [], "titulo": []})
    assert validar_datas_e_chaves("fontes.csv", vazio) == []


def test_enums_fechados_e_periodo():
    df = pl.DataFrame({"precisao": ["chute"]})
    assert validar_enums("balancos.csv", df)
    df = pl.DataFrame({"regiao": ["Nárnia"]})
    assert validar_enums("mortes.csv", df)
    df = pl.DataFrame({"status": ["CONFIRMADO"]})
    assert validar_enums("a_verificar.csv", df)
    df = pl.DataFrame({"periodo": ["novembro de 2026"]})
    assert validar_enums("chuvas_mensais.csv", df)
    df = pl.DataFrame({"periodo": ["2026-11"]})
    assert validar_enums("chuvas_mensais.csv", df) == []


# --- charts ---------------------------------------------------------------------


def test_grafico_vazio_e_dimensoes_invalidas():
    assert grafico_barras([], "r", "v") == "<p>Sem dados.</p>"
    assert grafico_barras_horizontais([], "r", "v") == "<p>Sem dados.</p>"
    itens = [{"r": "a", "v": 1}]
    with pytest.raises(ValueError):
        grafico_barras(itens, "r", "v", altura=86)
    with pytest.raises(ValueError):
        grafico_barras(itens, "r", "v", largura=0)
    with pytest.raises(ValueError):
        grafico_barras_horizontais(itens, "r", "v", cor="#12345")
    with pytest.raises(ValueError):
        grafico_barras_horizontais(itens, "r", "v", cor="red;}</style><script>")


def test_grafico_escapa_rotulo_e_sufixo_e_proporcao():
    itens = [{"r": "<script>alert(1)</script>", "v": 50}, {"r": "b", "v": 100}]
    svg = grafico_barras(itens, "r", "v", sufixo='"><img')
    assert "<script>" not in svg and "<img" not in svg
    assert "&lt;script&gt;" in svg
    horiz = grafico_barras_horizontais(itens, "r", "v")
    # barra do maior valor ocupa a área toda; a metade, metade da largura
    assert 'width="600.0"' in horiz and 'width="300.0"' in horiz


def test_esc_aspas_e_tipos():
    assert esc('a"b<c>&') == "a&quot;b&lt;c&gt;&amp;"
    assert esc(42) == "42"
    assert esc(None) == "None"


# --- metrics ----------------------------------------------------------------------


@pytest.mark.parametrize(
    "valor,esperado",
    [
        ("42", 42),
        (42, 42),
        ("42.0", 42),
        (42.0, 42),
        ("-3", -3),
        (None, None),
    ],
)
def test_int_estrito_aceita(valor, esperado):
    assert _int(valor) == esperado


@pytest.mark.parametrize("valor", ["1.5", "nan", "inf", "abc", True, False, float("nan")])
def test_int_estrito_recusa(valor):
    with pytest.raises(ValueError):
        _int(valor)


def test_float_finito_recusa_nao_finito():
    assert _float_finito("2.5") == 2.5
    for valor in ("nan", "inf", "-inf"):
        with pytest.raises(ValueError):
            _float_finito(valor)


def test_salvar_metricas_roundtrip_e_recusa_nan(tmp_path, monkeypatch):
    monkeypatch.setattr(metrics, "PROCESSED", tmp_path)
    caminho = salvar_metricas({"a": 1, "b": "chuva"})
    assert json.loads(caminho.read_text(encoding="utf-8")) == {"a": 1, "b": "chuva"}
    with pytest.raises(ValueError):
        salvar_metricas({"a": math.nan})


def test_resumo_build_extrai_so_os_campos_do_resumo():
    metricas = {
        "ultimo_balanco": {
            "data_balanco": "2026-11-08",
            "municipios_emergencia": 12,
            "mortes": 2,
            "desalojados": 120,
            "desabrigados": 12,
            "afetados": 600,
            "extra": "fora",
        },
        "a_verificar_total": 3,
    }
    resumo = json.loads(resumo_build(metricas))
    assert resumo == {
        "ultimo_balanco": "2026-11-08",
        "municipios_emergencia": 12,
        "mortes": 2,
        "desalojados": 120,
        "desabrigados": 12,
        "afetados": 600,
        "a_verificar": 3,
    }


# --- report ------------------------------------------------------------------------


def test_formatadores_do_relatorio():
    assert _fmt(None) == "não publicado"
    assert _fmt(2261055) == "2.261.055"
    assert _data_br("2026-11-08") == "08/11/2026"
    assert _mm(123.45) == "123,5 mm" or _mm(123.45) == "123,4 mm"


def test_lista_municipios_chave_generica_datada_e_ausente():
    generica = {
        "municipios_emergencia_lista": {"data_balanco": "2026-11-08", "total": 2, "por_regiao": []}
    }
    assert _lista_municipios(generica)["total"] == 2
    datada = {
        "emergencia_por_regiao_2026_11_08": [
            {"regiao": "Central", "municipios": 3},
            {"regiao": "Zona da Mata", "municipios": 4},
        ]
    }
    lista = _lista_municipios(datada)
    assert lista["data_balanco"] == "2026-11-08" and lista["total"] == 7
    assert _lista_municipios({}) == {"data_balanco": "", "total": 0, "por_regiao": []}
