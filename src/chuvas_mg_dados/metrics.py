"""Métricas da camada Gold — sempre calculadas dos CSVs, nunca digitadas.

Toda agregação é ordenada explicitamente (desempate por nome) para a
saída ser determinística byte a byte entre execuções e entre máquinas.
"""
from __future__ import annotations

import json
from pathlib import Path

import polars as pl

from .validate import RAW

REPO_ROOT = Path(__file__).resolve().parents[2]
PROCESSED = REPO_ROOT / "data" / "processed"


def _ler(nome: str) -> pl.DataFrame:
    return pl.read_csv(RAW / nome, infer_schema_length=0)


def _int(valor) -> int | None:
    return None if valor is None else int(valor)


def calcular_metricas() -> dict:
    balancos = _ler("balancos.csv").sort("data_balanco")
    mortes = _ler("mortes.csv").sort("data")
    municipios = _ler("municipios_emergencia.csv")
    chuvas = _ler("chuvas_mensais.csv")
    eventos = _ler("eventos_extremos.csv")
    comparativo = _ler("comparativo_anos.csv").sort("data_referencia")
    a_verificar = _ler("a_verificar.csv")
    fontes = _ler("fontes.csv")
    anterior = {r["item"]: int(r["valor"]) for r in _ler("temporada_anterior.csv").iter_rows(named=True)}

    serie = []
    anterior_emerg = None
    for r in balancos.iter_rows(named=True):
        emerg = int(r["municipios_emergencia"])
        serie.append({
            "data_balanco": r["data_balanco"],
            "municipios_emergencia": emerg,
            "variacao_emergencia": None if anterior_emerg is None else emerg - anterior_emerg,
            "eventos_adversos": _int(r["eventos_adversos"]),
            "municipios_com_eventos": _int(r["municipios_com_eventos"]),
            "mortes": int(r["mortes"]),
            "desalojados": _int(r["desalojados"]),
            "desabrigados": _int(r["desabrigados"]),
            "afetados": _int(r["afetados"]),
            "fonte_id": r["fonte_id"],
        })
        anterior_emerg = emerg
    ultimo = serie[-1]
    primeiro = serie[0]

    por_regiao = (
        municipios.group_by("regiao").len()
        .sort(["len", "regiao"], descending=[True, False])
    )
    chuvas_lista = []
    for r in chuvas.iter_rows(named=True):
        acumulado = float(r["acumulado_mm"])
        normal = None if r["normal_mm"] is None else float(r["normal_mm"])
        chuvas_lista.append({
            "local": r["local"], "estacao": r["estacao"], "periodo": r["periodo"],
            "acumulado_mm": acumulado, "normal_mm": normal,
            "pct_da_normal": None if normal is None else round(acumulado / normal * 100, 1),
            "observacao": r["observacao"], "fonte_id": r["fonte_id"],
        })
    chuvas_lista.sort(key=lambda c: (-(c["pct_da_normal"] or 0), c["local"], c["estacao"]))

    comp = [{
        "data_referencia": r["data_referencia"],
        "municipios_emergencia": int(r["municipios_emergencia"]),
        "desalojados": int(r["desalojados"]),
        "desabrigados": int(r["desabrigados"]),
    } for r in comparativo.iter_rows(named=True)]

    return {
        "dataset": "chuvas-mg-dados",
        "versao": "1.0.0",
        "gerado_em": "2026-12-12",
        "temporada": "2026/2027 (desde 2026-10-01)",
        "ultimo_balanco": ultimo,
        "primeiro_balanco": primeiro,
        "crescimento_emergencia_pct": round(
            (ultimo["municipios_emergencia"] / primeiro["municipios_emergencia"] - 1) * 100, 1),
        "serie_balancos": serie,
        "mortes_total": len(mortes),
        "mortes_por_regiao": [
            {"regiao": r["regiao"], "mortes": r["len"]}
            for r in mortes.group_by("regiao").len()
            .sort(["len", "regiao"], descending=[True, False]).iter_rows(named=True)
        ],
        "municipios_emergencia_2026_11_18": len(municipios),
        "emergencia_por_regiao_2026_11_18": [
            {"regiao": r["regiao"], "municipios": r["len"]} for r in por_regiao.iter_rows(named=True)
        ],
        "chuvas_mensais": chuvas_lista,
        "maior_pct_da_normal": chuvas_lista[0],
        "eventos_extremos_total": len(eventos),
        "comparativo_anos": comp,
        "temporada_anterior": anterior,
        "a_verificar_total": len(a_verificar),
        "fontes_total": len(fontes),
        "divergencias": [
            {"item": r["item"], "alegacao": r["alegacao"], "status": r["status"]}
            for r in a_verificar.iter_rows(named=True)
        ],
    }


def salvar_metricas(metricas: dict) -> Path:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    caminho = PROCESSED / "metricas.json"
    caminho.write_text(json.dumps(metricas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return caminho
