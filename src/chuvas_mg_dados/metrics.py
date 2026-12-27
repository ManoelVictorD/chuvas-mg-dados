"""Métricas da camada Gold — sempre calculadas dos CSVs, nunca digitadas.

Toda agregação é ordenada explicitamente (desempate por nome) para a
saída ser determinística byte a byte entre execuções e entre máquinas.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import polars as pl

from .validate import RAW

REPO_ROOT = Path(__file__).resolve().parents[2]
PROCESSED = REPO_ROOT / "data" / "processed"


def _ler(nome: str) -> pl.DataFrame:
    return pl.read_csv(RAW / nome, infer_schema_length=0)


def _int(valor) -> int | None:
    """Inteiro estrito: "1.5"/"nan"/lixo viram erro claro, nunca número torto."""
    if valor is None:
        return None
    if isinstance(valor, bool):
        raise ValueError(f"valor inteiro inválido: {valor!r}")
    try:
        return int(valor)
    except (TypeError, ValueError):
        # Não é inteiro direto: cai para a leitura como número decimal
        # logo abaixo, que rejeita com erro claro se também falhar.
        pass
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"valor inteiro inválido: {valor!r}") from None
    if not math.isfinite(numero) or not numero.is_integer():
        raise ValueError(f"valor inteiro inválido: {valor!r}")
    return int(numero)


def _float_finito(valor) -> float:
    numero = float(valor)
    if not math.isfinite(numero):
        raise ValueError(f"valor não finito no dataset: {valor!r}")
    return numero


def _gerado_em(fontes: pl.DataFrame) -> str:
    """Data de geração derivada dos dados (manifesto), nunca digitada.

    Derivar (e não date.today()) mantém a reprodutibilidade byte a byte:
    reconstruir o mesmo dataset gera o mesmo metricas.json em qualquer dia.
    """
    manifesto = RAW / "manifest.json"
    if manifesto.exists():
        try:
            valor = json.loads(manifesto.read_text(encoding="utf-8")).get("gerado_em")
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
            valor = None
        if isinstance(valor, str) and valor:
            return valor
    acessos = [str(v) for v in fontes["data_acesso"].to_list()] if len(fontes) else []
    return max(acessos) if acessos else "sem-data"


def calcular_metricas() -> dict:
    balancos = _ler("balancos.csv").sort("data_balanco")
    mortes = _ler("mortes.csv").sort("data")
    municipios = _ler("municipios_emergencia.csv")
    chuvas = _ler("chuvas_mensais.csv")
    eventos = _ler("eventos_extremos.csv")
    comparativo = _ler("comparativo_anos.csv").sort("data_referencia")
    a_verificar = _ler("a_verificar.csv")
    fontes = _ler("fontes.csv")
    anterior_linhas = list(_ler("temporada_anterior.csv").iter_rows(named=True))
    if len({r["item"] for r in anterior_linhas}) != len(anterior_linhas):
        raise ValueError("temporada_anterior.csv: item duplicado")
    anterior = {r["item"]: _int(r["valor"]) for r in anterior_linhas}
    anterior_detalhes = {r["item"]: r["detalhe"] for r in anterior_linhas}
    if not len(balancos):
        raise ValueError("balancos.csv sem linhas — métricas impossíveis")
    if not len(chuvas):
        raise ValueError("chuvas_mensais.csv sem linhas — métricas impossíveis")

    serie = []
    anterior_emerg = None
    for r in balancos.iter_rows(named=True):
        emerg = _int(r["municipios_emergencia"])
        serie.append(
            {
                "data_balanco": r["data_balanco"],
                "municipios_emergencia": emerg,
                "variacao_emergencia": None
                if anterior_emerg is None or emerg is None
                else emerg - anterior_emerg,
                "eventos_adversos": _int(r["eventos_adversos"]),
                "municipios_com_eventos": _int(r["municipios_com_eventos"]),
                "mortes": _int(r["mortes"]),
                "desalojados": _int(r["desalojados"]),
                "desabrigados": _int(r["desabrigados"]),
                "afetados": _int(r["afetados"]),
                "fonte_id": r["fonte_id"],
            }
        )
        anterior_emerg = emerg
    ultimo = serie[-1]
    primeiro = serie[0]

    por_regiao = (
        municipios.group_by("regiao").len().sort(["len", "regiao"], descending=[True, False])
    )
    chuvas_lista = []
    for r in chuvas.iter_rows(named=True):
        acumulado = _float_finito(r["acumulado_mm"])
        normal = None if r["normal_mm"] is None else _float_finito(r["normal_mm"])
        chuvas_lista.append(
            {
                "local": r["local"],
                "estacao": r["estacao"],
                "periodo": r["periodo"],
                "acumulado_mm": acumulado,
                "normal_mm": normal,
                "pct_da_normal": None if normal is None else round(acumulado / normal * 100, 1),
                "observacao": r["observacao"],
                "fonte_id": r["fonte_id"],
            }
        )
    chuvas_lista.sort(key=lambda c: (-(c["pct_da_normal"] or 0), c["local"], c["estacao"]))

    comp = [
        {
            "data_referencia": r["data_referencia"],
            "municipios_emergencia": _int(r["municipios_emergencia"]),
            "desalojados": _int(r["desalojados"]),
            "desabrigados": _int(r["desabrigados"]),
        }
        for r in comparativo.iter_rows(named=True)
    ]

    if len(mortes) != ultimo["mortes"]:
        raise ValueError(
            f"mortes.csv ({len(mortes)} linhas) diverge do último balanço "
            f"({ultimo['mortes']} mortes)"
        )
    # Lista nominal de municípios: data derivada dos dados, não digitada.
    datas_lista = (
        sorted({str(v) for v in municipios["data_balanco"].to_list()}) if len(municipios) else []
    )
    data_lista = datas_lista[-1] if datas_lista else ""
    sufixo_lista = data_lista.replace("-", "_")
    por_regiao_lista = [
        {"regiao": r["regiao"], "municipios": r["len"]} for r in por_regiao.iter_rows(named=True)
    ]
    crescimento = (
        None
        if not primeiro["municipios_emergencia"]
        else round(
            (ultimo["municipios_emergencia"] / primeiro["municipios_emergencia"] - 1) * 100, 1
        )
    )

    return {
        "dataset": "chuvas-mg-dados",
        "versao": "1.0.0",
        "gerado_em": _gerado_em(fontes),
        "temporada": "2026/2027 (desde 2026-10-01)",
        "ultimo_balanco": ultimo,
        "primeiro_balanco": primeiro,
        "crescimento_emergencia_pct": crescimento,
        "serie_balancos": serie,
        "mortes_total": len(mortes),
        "mortes_por_regiao": [
            {"regiao": r["regiao"], "mortes": r["len"]}
            for r in mortes.group_by("regiao")
            .len()
            .sort(["len", "regiao"], descending=[True, False])
            .iter_rows(named=True)
        ],
        # Chave genérica (consumidores novos) + chave datada derivada da
        # data real da lista (compatibilidade, sem envelhecer digitada).
        "municipios_emergencia_lista": {
            "data_balanco": data_lista,
            "total": len(municipios),
            "por_regiao": por_regiao_lista,
        },
        f"municipios_emergencia_{sufixo_lista}": len(municipios),
        f"emergencia_por_regiao_{sufixo_lista}": por_regiao_lista,
        "chuvas_mensais": chuvas_lista,
        "maior_pct_da_normal": chuvas_lista[0],
        "eventos_extremos_total": len(eventos),
        "comparativo_anos": comp,
        "temporada_anterior": anterior,
        "temporada_anterior_detalhes": anterior_detalhes,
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
    caminho.write_text(
        json.dumps(metricas, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return caminho
