#!/usr/bin/env python3
"""Gera notebooks/chuvas-mg-2026.ipynb (fonte única; execute com nbconvert)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def md(texto: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": texto}


def code(texto: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": texto,
    }


CELULAS = [
    md(
        "# Chuvas em MG 2026 — análise reproduzível\n\n"
        "Período chuvoso em Minas Gerais: temporada 2026/2027 (desde 01/10/2026) "
        "pelos balanços da Defesa Civil MG, acumulados do INMET e das prefeituras, "
        "alertas INMET/CEMADEN e o contexto do desastre da Zona da Mata "
        "(fevereiro/2026).\n\n"
        "**Regra do dataset:** só é fato o que tem fonte citada em "
        "`data/raw/fontes.csv`. Divergências ficam em `data/raw/a_verificar.csv` "
        "e nunca entram como número."
    ),
    code(
        "import sys\nfrom pathlib import Path\n\n"
        "sys.path.insert(0, str(Path.cwd().parent / 'src'))\n"
        "import duckdb\nimport polars as pl\n\n"
        "from chuvas_mg_dados.build import construir_dataset\n"
        "from chuvas_mg_dados.validate import RAW, validar_tudo\n\n"
        "erros = validar_tudo()\nassert not erros, erros\n"
        "metricas = construir_dataset()\n"
        "print('validação OK; último balanço:', metricas['ultimo_balanco'])"
    ),
    md("## 1. A temporada acelera: municípios em emergência por balanço"),
    code(
        "balancos = pl.read_csv(RAW / 'balancos.csv', infer_schema_length=0).sort('data_balanco')\n"
        "balancos.select(['data_balanco', 'municipios_emergencia', 'eventos_adversos',\n"
        "                 'mortes', 'desalojados', 'desabrigados', 'afetados'])"
    ),
    code(
        "primeiro, ultimo = metricas['primeiro_balanco'], metricas['ultimo_balanco']\n"
        "print(f\"{primeiro['municipios_emergencia']} municípios em {primeiro['data_balanco']} -> \"\n"
        "      f\"{ultimo['municipios_emergencia']} em {ultimo['data_balanco']} \"\n"
        "      f\"(+{metricas['crescimento_emergencia_pct']}%)\")"
    ),
    md("## 2. O mesmo cálculo em SQL (DuckDB) — os motores têm que concordar"),
    code(
        "con = duckdb.connect(str(Path.cwd().parent / 'data/processed/chuvas.duckdb'), read_only=True)\n"
        "con.execute('SELECT * FROM vw_evolucao_balancos').fetchdf() if False else \\\n"
        "    con.execute('SELECT * FROM vw_evolucao_balancos').fetchall()"
    ),
    md("## 3. Onde a emergência se concentra (lista nominal mais recente)"),
    code("pl.DataFrame(metricas['municipios_emergencia_lista']['por_regiao'])"),
    md("## 4. Chuva contra a normal climatológica"),
    code(
        "chuvas = pl.DataFrame(metricas['chuvas_mensais'])\n"
        "chuvas.select(['local', 'estacao', 'periodo', 'acumulado_mm', 'normal_mm', 'pct_da_normal'])"
    ),
    md("## 5. Comparativo com 2024 e 2025 (recortes diferentes — ler a nota)"),
    code("pl.DataFrame(metricas['comparativo_anos'])"),
    md("## 6. Divergências documentadas (não são fato)"),
    code("pl.DataFrame(metricas['divergencias']).select(['item', 'status'])"),
    md(
        "## Conclusão\n\n"
        "A temporada 2026/2027 acelerou antes do auge do verão: os decretos de "
        "emergência mais que quadruplicaram em cinco semanas, novembro quebrou o "
        "recorde histórico em Juiz de Fora e a Zona da Mata — palco do desastre de "
        "fevereiro de 2026 — concentra a maior parte dos municípios em emergência. "
        "Ao mesmo tempo, os balanços oficiais divergem entre si (afetados, "
        "desabrigados, contagem de municípios): quem usa o número sem ler a "
        "divergência está usando o número errado."
    ),
]


def main() -> None:
    notebook = {
        "cells": CELULAS,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    destino = ROOT / "notebooks" / "chuvas-mg-2026.ipynb"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(destino)


if __name__ == "__main__":
    main()
