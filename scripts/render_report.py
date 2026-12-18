#!/usr/bin/env python3
"""Gera report/index.html a partir de data/processed/metricas.json."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from chuvas_mg_dados.report import salvar_relatorio  # noqa: E402

if __name__ == "__main__":
    print(salvar_relatorio())
