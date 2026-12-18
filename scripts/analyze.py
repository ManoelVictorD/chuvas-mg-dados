#!/usr/bin/env python3
"""Cross-engine: as mesmas agregações em DuckDB (SQL) e Polars, comparadas.

Se os dois motores discordarem, o script sai com erro — é a trava contra
número errado silencioso no relatório e no dashboard.
"""

import sys
from pathlib import Path

import duckdb
import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from chuvas_mg_dados.build import PROCESSED  # noqa: E402
from chuvas_mg_dados.validate import RAW  # noqa: E402


def main() -> int:
    caminho_duck = PROCESSED / "chuvas.duckdb"
    if not caminho_duck.exists():
        print("DuckDB ausente — rode scripts/build_dataset.py antes.")
        return 1
    con = duckdb.connect(str(caminho_duck), read_only=True)
    try:
        duck_ultimo = con.execute(
            "SELECT municipios_emergencia, mortes FROM balancos ORDER BY data_balanco DESC LIMIT 1"
        ).fetchone()
        duck_regiao = con.execute(
            "SELECT regiao, municipios FROM vw_emergencia_por_regiao"
        ).fetchall()
        duck_chuva = con.execute(
            "SELECT local, pct_da_normal FROM vw_chuva_vs_normal "
            "WHERE pct_da_normal IS NOT NULL ORDER BY pct_da_normal DESC LIMIT 1"
        ).fetchone()
        duck_total = con.execute("SELECT COUNT(*) FROM balancos").fetchone()[0]
    finally:
        con.close()

    balancos = pl.read_csv(RAW / "balancos.csv", infer_schema_length=0).sort("data_balanco")
    if not len(balancos):
        print("balancos.csv sem linhas — nada para comparar.")
        return 1
    if duck_ultimo is None or duck_chuva is None:
        print("DuckDB vazio/sem chuva com normal — reconstrua com build_dataset.py.")
        return 1
    if duck_total != len(balancos):
        print(
            f"DuckDB desatualizado: {duck_total} balanços no banco, "
            f"{len(balancos)} no CSV — reconstrua com build_dataset.py."
        )
        return 1
    polars_ultimo = (int(balancos["municipios_emergencia"][-1]), int(balancos["mortes"][-1]))
    municipios = pl.read_csv(RAW / "municipios_emergencia.csv", infer_schema_length=0)
    polars_regiao = [
        (r["regiao"], r["len"])
        for r in municipios.group_by("regiao")
        .len()
        .sort(["len", "regiao"], descending=[True, False])
        .iter_rows(named=True)
    ]
    chuvas = pl.read_csv(RAW / "chuvas_mensais.csv", infer_schema_length=0).with_columns(
        (
            pl.col("acumulado_mm").cast(pl.Float64, strict=False)
            / pl.col("normal_mm").cast(pl.Float64, strict=False)
            * 100
        )
        .round(1)
        .alias("pct")
    )
    com_pct = chuvas.filter(pl.col("pct").is_not_null() & pl.col("pct").is_finite())
    if not len(com_pct):
        print("chuvas_mensais.csv sem % da normal calculável.")
        return 1
    topo = com_pct.sort("pct", descending=True).row(0, named=True)
    polars_chuva = (topo["local"], topo["pct"])

    erros = []
    if tuple(duck_ultimo) != polars_ultimo:
        erros.append(f"último balanço: DuckDB {duck_ultimo} != Polars {polars_ultimo}")
    if [tuple(r) for r in duck_regiao] != polars_regiao:
        erros.append(f"emergência por região: DuckDB {duck_regiao} != Polars {polars_regiao}")
    if duck_chuva[0] != polars_chuva[0] or abs(duck_chuva[1] - polars_chuva[1]) > 0.05:
        erros.append(f"maior % da normal: DuckDB {duck_chuva} != Polars {polars_chuva}")
    if erros:
        print("DIVERGÊNCIA ENTRE MOTORES:")
        for erro in erros:
            print("-", erro)
        return 1
    print(
        f"OK cross-engine: último balanço {polars_ultimo}, "
        f"{len(polars_regiao)} regiões, maior % da normal {polars_chuva}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
