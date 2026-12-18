#!/usr/bin/env python3
"""Valida os CSVs brutos, constrói o DuckDB e gera as métricas (Gold)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chuvas_mg_dados.build import construir_dataset, resumo_build  # noqa: E402

if __name__ == "__main__":
    print(resumo_build(construir_dataset()))
