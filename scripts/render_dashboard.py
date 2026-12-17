#!/usr/bin/env python3
"""Gera docs/data-metricas.js + docs/data-listas.js (dashboard).

Valida o contrato antes de gerar e recalcula as métricas na hora (nunca
lê metricas.json velho). JSON com allow_nan=False e "</" escapado: o
arquivo é externo hoje, mas continua seguro se um dia for inline.
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from chuvas_mg_dados.metrics import calcular_metricas  # noqa: E402
from chuvas_mg_dados.validate import RAW, validar_tudo  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _csv(nome: str) -> list[dict]:
    with open(RAW / nome, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> int:
    erros = validar_tudo()
    if erros:
        print("validação falhou — dados NÃO gerados:")
        for erro in erros:
            print("-", erro)
        return 1
    metricas = calcular_metricas()
    dados = {
        "metricas": metricas,
        "mortes": _csv("mortes.csv"),
        "municipios": _csv("municipios_emergencia.csv"),
        "eventos": _csv("eventos_extremos.csv"),
        "alertas": _csv("alertas.csv"),
        "fontes": _csv("fontes.csv"),
    }
    # Dois arquivos (monolito de UI <= 800 linhas, A89): métricas e listas.
    # window.DADOS final é idêntico ao data.js único anterior.
    def _dump(obj) -> str:
        texto = json.dumps(obj, ensure_ascii=False, indent=1, allow_nan=False)
        return texto.replace("</", "<\\/").replace("\u2028", "\\u2028").replace(
            "\u2029", "\\u2029"
        )

    cabecalho = "// Gerado por scripts/render_dashboard.py — não editar à mão.\n"
    destino_metricas = ROOT / "docs" / "data-metricas.js"
    destino_metricas.write_text(
        cabecalho + "window.DADOS = " + _dump({"metricas": dados["metricas"]}) + ";\n",
        encoding="utf-8")
    listas = {k: dados[k] for k in ("mortes", "municipios", "eventos", "alertas", "fontes")}
    destino_listas = ROOT / "docs" / "data-listas.js"
    destino_listas.write_text(
        cabecalho + "Object.assign(window.DADOS, " + _dump(listas) + ");\n",
        encoding="utf-8")
    print(destino_metricas)
    print(destino_listas)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
