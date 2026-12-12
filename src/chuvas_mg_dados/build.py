"""Build do dataset (Bronze → Silver → Gold).

- Bronze: CSVs brutos em data/raw (versionados, nunca alterados pelo build).
- Silver: validação + tipagem + DuckDB em data/processed/chuvas.duckdb.
- Gold: métricas em data/processed/metricas.json + séries ordenadas em CSV.

Idempotente e determinístico: rodar duas vezes gera os mesmos arquivos
byte a byte (ordenação explícita em toda saída).
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import polars as pl

from .metrics import calcular_metricas, salvar_metricas
from .validate import RAW, ErroValidacao, validar_tudo

REPO_ROOT = Path(__file__).resolve().parents[2]
PROCESSED = REPO_ROOT / "data" / "processed"


def construir_duckdb(caminho: Path) -> None:
    """Carrega os CSVs validados no DuckDB e cria as views da camada Gold."""
    if caminho.exists():
        caminho.unlink()
    con = duckdb.connect(str(caminho))
    try:
        con.execute(
            "CREATE TABLE balancos AS SELECT CAST(data_balanco AS DATE) AS data_balanco, "
            "CAST(municipios_emergencia AS INTEGER) AS municipios_emergencia, "
            "CAST(eventos_adversos AS INTEGER) AS eventos_adversos, "
            "CAST(municipios_com_eventos AS INTEGER) AS municipios_com_eventos, "
            "CAST(mortes AS INTEGER) AS mortes, "
            "CAST(desalojados AS INTEGER) AS desalojados, "
            "CAST(desabrigados AS INTEGER) AS desabrigados, "
            "CAST(afetados AS INTEGER) AS afetados, precisao, fonte_id "
            "FROM read_csv_auto(?)", [str(RAW / "balancos.csv")])
        con.execute(
            "CREATE TABLE mortes AS SELECT CAST(data AS DATE) AS data, municipio, regiao, "
            "circunstancia, fonte_id FROM read_csv_auto(?)", [str(RAW / "mortes.csv")])
        con.execute(
            "CREATE TABLE municipios_emergencia AS SELECT municipio, regiao, "
            "CAST(data_balanco AS DATE) AS data_balanco, fonte_id FROM read_csv_auto(?)",
            [str(RAW / "municipios_emergencia.csv")])
        con.execute(
            "CREATE TABLE chuvas_mensais AS SELECT local, estacao, periodo, "
            "CAST(acumulado_mm AS DOUBLE) AS acumulado_mm, "
            "CAST(normal_mm AS DOUBLE) AS normal_mm, observacao, fonte_id "
            "FROM read_csv_auto(?)", [str(RAW / "chuvas_mensais.csv")])
        con.execute(
            "CREATE TABLE eventos_extremos AS SELECT CAST(data AS DATE) AS data, local, "
            "descricao, CAST(acumulado_mm AS DOUBLE) AS acumulado_mm, janela, fonte_id "
            "FROM read_csv_auto(?)", [str(RAW / "eventos_extremos.csv")])
        con.execute(
            "CREATE OR REPLACE VIEW vw_evolucao_balancos AS "
            "SELECT data_balanco, municipios_emergencia, "
            "municipios_emergencia - LAG(municipios_emergencia) OVER (ORDER BY data_balanco) "
            "AS variacao_emergencia, mortes, desalojados, desabrigados, afetados "
            "FROM balancos ORDER BY data_balanco")
        con.execute(
            "CREATE OR REPLACE VIEW vw_emergencia_por_regiao AS "
            "SELECT regiao, COUNT(*) AS municipios FROM municipios_emergencia "
            "GROUP BY regiao ORDER BY municipios DESC, regiao")
        con.execute(
            "CREATE OR REPLACE VIEW vw_chuva_vs_normal AS "
            "SELECT local, estacao, periodo, acumulado_mm, normal_mm, "
            "ROUND(acumulado_mm / NULLIF(normal_mm, 0) * 100, 1) AS pct_da_normal "
            "FROM chuvas_mensais ORDER BY pct_da_normal DESC NULLS LAST, local, estacao")
    finally:
        con.close()


def construir_dataset() -> dict:
    """Roda validação + DuckDB + métricas. Retorna as métricas calculadas."""
    erros = validar_tudo()
    if erros:
        raise ErroValidacao("validação falhou:\n- " + "\n- ".join(erros))
    PROCESSED.mkdir(parents=True, exist_ok=True)
    construir_duckdb(PROCESSED / "chuvas.duckdb")
    metricas = calcular_metricas()
    salvar_metricas(metricas)
    balancos = pl.read_csv(RAW / "balancos.csv", infer_schema_length=0)
    balancos.sort("data_balanco").write_csv(PROCESSED / "serie_balancos.csv")
    chuvas = pl.read_csv(RAW / "chuvas_mensais.csv", infer_schema_length=0)
    chuvas.sort(["local", "periodo", "estacao"]).write_csv(PROCESSED / "chuvas_mensais.csv")
    return metricas


def resumo_build(metricas: dict) -> str:
    ultimo = metricas["ultimo_balanco"]
    return json.dumps({
        "ultimo_balanco": ultimo["data_balanco"],
        "municipios_emergencia": ultimo["municipios_emergencia"],
        "mortes": ultimo["mortes"],
        "desalojados": ultimo["desalojados"],
        "desabrigados": ultimo["desabrigados"],
        "afetados": ultimo["afetados"],
        "a_verificar": metricas["a_verificar_total"],
    }, ensure_ascii=False, indent=2)
