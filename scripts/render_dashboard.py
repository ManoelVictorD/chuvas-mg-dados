#!/usr/bin/env python3
"""Gera docs/data.js (dados do dashboard) a partir das métricas + CSVs."""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from chuvas_mg_dados.metrics import PROCESSED  # noqa: E402
from chuvas_mg_dados.validate import RAW  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _csv(nome: str) -> list[dict]:
    with open(RAW / nome, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    metricas = json.loads((PROCESSED / "metricas.json").read_text(encoding="utf-8"))
    dados = {
        "metricas": metricas,
        "mortes": _csv("mortes.csv"),
        "municipios": _csv("municipios_emergencia.csv"),
        "eventos": _csv("eventos_extremos.csv"),
        "alertas": _csv("alertas.csv"),
        "fontes": _csv("fontes.csv"),
    }
    destino = ROOT / "docs" / "data.js"
    destino.write_text(
        "// Gerado por scripts/render_dashboard.py — não editar à mão.\n"
        "window.DADOS = " + json.dumps(dados, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8")
    print(destino)


if __name__ == "__main__":
    main()
