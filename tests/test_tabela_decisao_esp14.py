"""ESP-14 (ISTQB 4.2.3, 2026-12-25): tabela de decisão de validar_balancos.

Condições: data válida na janela, data duplicada, contagem negativa ou
não inteira, mortes acumuladas diminuindo e municípios em emergência
diminuindo. Cobertura medida: 8/8 colunas viáveis executadas abaixo.
"""

import polars as pl

from chuvas_mg_dados.validate import validar_balancos


def balancos(linhas):
    return pl.DataFrame(
        {
            "data_balanco": [linha[0] for linha in linhas],
            "municipios_emergencia": [linha[1] for linha in linhas],
            "mortes": [linha[2] for linha in linhas],
        },
        schema={
            "data_balanco": pl.String,
            "municipios_emergencia": pl.String,
            "mortes": pl.String,
        },
    )


def test_coluna_1_serie_valida_sem_erro():
    df = balancos([("2026-12-20", "10", "2"), ("2026-12-21", "12", "3")])
    assert validar_balancos(df) == []


def test_coluna_2_data_invalida():
    df = balancos([("21/12/2026", "10", "2")])
    assert any("data_balanco inválida" in erro for erro in validar_balancos(df))


def test_coluna_3_data_fora_da_janela():
    df = balancos([("2027-01-05", "10", "2")])
    assert any("data_balanco inválida" in erro for erro in validar_balancos(df))


def test_coluna_4_data_duplicada():
    df = balancos([("2026-12-20", "10", "2"), ("2026-12-20", "10", "2")])
    assert any("duplicada" in erro for erro in validar_balancos(df))


def test_coluna_5_contagem_negativa_e_nao_inteira():
    df = balancos([("2026-12-20", "-1", "muitas")])
    erros = validar_balancos(df)
    assert any("negativo" in erro for erro in erros)
    assert any("não-inteiro" in erro for erro in erros)


def test_coluna_6_mortes_acumuladas_diminuindo():
    df = balancos([("2026-12-20", "10", "5"), ("2026-12-21", "12", "4")])
    assert any("mortes acumuladas" in erro for erro in validar_balancos(df))


def test_coluna_7_municipios_em_emergencia_diminuindo():
    df = balancos([("2026-12-20", "12", "2"), ("2026-12-21", "10", "2")])
    assert any("municípios em emergência" in erro for erro in validar_balancos(df))


def test_coluna_8_fora_de_ordem_conferido_pela_data():
    df = balancos([("2026-12-21", "12", "3"), ("2026-12-20", "10", "2")])
    assert validar_balancos(df) == []
