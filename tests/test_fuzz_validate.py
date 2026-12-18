"""A46 — fuzz determinístico da validação: dado hostil vira erro
registrado, nunca crash obscuro nem número silencioso (NaN/Infinity)."""

import polars as pl

from chuvas_mg_dados.validate import _data_valida, validar_balancos, validar_chuvas, validar_fontes

HOSTIL = [
    None,
    "",
    "nan",
    "NaN",
    "inf",
    "-inf",
    "1e308",
    "-5",
    "0",
    "abc",
    "2027-02-30",
    "9999-99-99",
    "<script>",
    "9" * 5000,
    " 12 ",
    "1,5",
]


def test_fuzz_datas():
    for v in HOSTIL:
        assert isinstance(_data_valida(v), bool)
    assert _data_valida("2026-02-30") is False
    assert _data_valida("2026-12-12") is True


def test_fuzz_chuvas_nan_inf_rejeitados():
    for v in HOSTIL:
        df = pl.DataFrame({"acumulado_mm": [v]}, schema={"acumulado_mm": pl.String})
        erros = validar_chuvas(df, "fuzz.csv")
        assert isinstance(erros, list)
    for v in ["nan", "inf", "-inf", "-5", "0", "abc"]:
        df = pl.DataFrame({"acumulado_mm": [v]}, schema={"acumulado_mm": pl.String})
        assert validar_chuvas(df, "fuzz.csv"), v
    df = pl.DataFrame({"acumulado_mm": ["451.8"]}, schema={"acumulado_mm": pl.String})
    assert validar_chuvas(df, "fuzz.csv") == []


def test_fuzz_balancos_nao_quebra():
    for v in HOSTIL:
        df = pl.DataFrame(
            {
                "data_balanco": ["2026-12-11"],
                "municipios_emergencia": [v],
                "mortes": [v],
                "desalojados": [v],
            },
            schema={
                "data_balanco": pl.String,
                "municipios_emergencia": pl.String,
                "mortes": pl.String,
                "desalojados": pl.String,
            },
        )
        assert isinstance(validar_balancos(df), list)


def test_fuzz_fontes_url():
    for v in HOSTIL:
        df = pl.DataFrame(
            {"fonte_id": ["f1"], "url": [v]}, schema={"fonte_id": pl.String, "url": pl.String}
        )
        erros = validar_fontes(df, {"f1", "inexistente"})
        assert any("ausente" in e for e in erros)
