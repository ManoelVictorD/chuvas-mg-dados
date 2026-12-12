import json

import duckdb

from chuvas_mg_dados.build import PROCESSED, construir_dataset


def test_build_gera_metricas_e_duckdb():
    metricas = construir_dataset()
    assert (PROCESSED / "metricas.json").exists()
    assert (PROCESSED / "chuvas.duckdb").exists()
    salvo = json.loads((PROCESSED / "metricas.json").read_text(encoding="utf-8"))
    assert salvo["ultimo_balanco"] == metricas["ultimo_balanco"]


def test_duckdb_views_concordam_com_metricas():
    metricas = construir_dataset()
    con = duckdb.connect(str(PROCESSED / "chuvas.duckdb"), read_only=True)
    try:
        ultimo = con.execute(
            "SELECT municipios_emergencia, mortes FROM balancos "
            "ORDER BY data_balanco DESC LIMIT 1").fetchone()
        regioes = con.execute("SELECT regiao, municipios FROM vw_emergencia_por_regiao").fetchall()
    finally:
        con.close()
    assert ultimo == (70, 5)
    assert regioes[0] == ("Zona da Mata", 9)
    assert sum(r[1] for r in regioes) == metricas["municipios_emergencia_lista"]["total"]


def test_build_deterministico():
    construir_dataset()
    primeira = (PROCESSED / "metricas.json").read_bytes()
    construir_dataset()
    assert (PROCESSED / "metricas.json").read_bytes() == primeira
