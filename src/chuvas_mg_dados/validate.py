"""Validação dos dados brutos (camada Bronze → Silver).

Regras (nunca quebram por dado ruim — baseline A10):
- todo arquivo do manifesto existe, tem as colunas declaradas e o nº de
  linhas do manifesto;
- campos obrigatórios não são nulos nem vazios (campo opcional vazio
  significa "não publicado" — nunca vira zero);
- datas são ISO (YYYY-MM-DD) dentro da janela do estudo;
- contagens são inteiros >= 0; acumulados de chuva são números > 0;
- toda fonte_id usada existe em fontes.csv e toda URL é HTTPS;
- a_verificar.csv nunca é usado como fato (é registro de divergências).
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import polars as pl

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW = REPO_ROOT / "data" / "raw"

OBRIGATORIOS = {
    "balancos.csv": ["data_balanco", "municipios_emergencia", "mortes", "precisao", "fonte_id"],
    "mortes.csv": ["data", "municipio", "regiao", "circunstancia", "fonte_id"],
    "municipios_emergencia.csv": ["municipio", "regiao", "data_balanco", "fonte_id"],
    "chuvas_mensais.csv": ["local", "estacao", "periodo", "acumulado_mm", "observacao", "fonte_id"],
    "eventos_extremos.csv": ["data", "local", "descricao", "acumulado_mm", "janela", "fonte_id"],
    "comparativo_anos.csv": ["data_referencia", "municipios_emergencia", "desalojados", "desabrigados", "fonte_id"],
    "alertas.csv": ["data", "orgao", "tipo", "abrangencia", "detalhe", "fonte_id"],
    "temporada_anterior.csv": ["item", "valor", "detalhe", "fonte_id"],
    "a_verificar.csv": ["item", "alegacao", "status", "fonte_consultada"],
    "fontes.csv": ["fonte_id", "titulo", "editor", "url", "data_publicacao", "data_acesso"],
}

DATA_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
JANELA = (date(2024, 1, 1), date(2026, 12, 31))


class ErroValidacao(ValueError):
    """Dado bruto fora do contrato — o build para, nunca segue com dado ruim."""


def carregar_csv(nome: str) -> pl.DataFrame:
    caminho = RAW / nome
    if not caminho.exists():
        raise ErroValidacao(f"arquivo ausente: {nome}")
    try:
        return pl.read_csv(caminho, infer_schema_length=0)
    except Exception as exc:  # dado malformado não vira crash obscuro (A10)
        raise ErroValidacao(f"{nome}: CSV malformado ou ilegível: {exc}") from exc


def validar_colunas_e_nulos(nome: str, df: pl.DataFrame) -> list[str]:
    erros = []
    for coluna in OBRIGATORIOS[nome]:
        if coluna not in df.columns:
            erros.append(f"{nome}: coluna obrigatória ausente: {coluna}")
            continue
        serie = df[coluna]
        if serie.null_count() > 0:
            erros.append(f"{nome}: coluna {coluna} tem {serie.null_count()} valor(es) nulo(s)")
        elif serie.dtype == pl.String and serie.str.strip_chars().eq("").sum():
            erros.append(f"{nome}: coluna {coluna} tem valor(es) vazio(s)")
    return erros


def _data_valida(valor: str) -> bool:
    if not DATA_RE.match(str(valor)):
        return False
    try:
        d = date.fromisoformat(str(valor))
    except ValueError:
        return False
    return JANELA[0] <= d <= JANELA[1]


def validar_balancos(df: pl.DataFrame) -> list[str]:
    erros = []
    for valor in df["data_balanco"].to_list():
        if not _data_valida(valor):
            erros.append(f"balancos.csv: data_balanco inválida: {valor}")
    if df["data_balanco"].is_duplicated().any():
        erros.append("balancos.csv: data_balanco duplicada")
    for coluna in ["municipios_emergencia", "eventos_adversos", "municipios_com_eventos",
                   "mortes", "desalojados", "desabrigados", "afetados"]:
        if coluna not in df.columns:
            continue
        valores = df[coluna].cast(pl.Int64, strict=False)
        preenchidos = df[coluna].is_not_null()
        if (preenchidos & valores.is_null()).any():
            erros.append(f"balancos.csv: {coluna} não-inteiro")
        elif (valores.drop_nulls() < 0).any():
            erros.append(f"balancos.csv: {coluna} negativo")
    mortes = df.sort("data_balanco")["mortes"].cast(pl.Int64, strict=False).drop_nulls().to_list()
    if mortes != sorted(mortes):
        erros.append("balancos.csv: mortes acumuladas não podem diminuir entre balanços")
    emerg = df.sort("data_balanco")["municipios_emergencia"].cast(pl.Int64, strict=False).drop_nulls().to_list()
    if emerg != sorted(emerg):
        erros.append("balancos.csv: municípios em emergência não podem diminuir na série")
    return erros


def validar_chuvas(df: pl.DataFrame, nome: str) -> list[str]:
    erros = []
    acumulado = df["acumulado_mm"].cast(pl.Float64, strict=False)
    if acumulado.is_null().any() or not acumulado.is_finite().all() or (acumulado <= 0).any():
        erros.append(f"{nome}: acumulado_mm inválido (nulo, não-numérico ou <= 0)")
    if "normal_mm" in df.columns:
        normal = df["normal_mm"].cast(pl.Float64, strict=False)
        preenchidos = df["normal_mm"].is_not_null()
        if (preenchidos & (normal.is_null() | ~normal.is_finite() | (normal <= 0))).any():
            erros.append(f"{nome}: normal_mm inválido")
    return erros


def validar_fontes(df: pl.DataFrame, usados: set[str]) -> list[str]:
    erros = []
    if df["fonte_id"].is_duplicated().any():
        erros.append("fontes.csv: fonte_id duplicado")
    declaradas = set(df["fonte_id"].to_list())
    for fonte in sorted(usados - declaradas):
        erros.append(f"fonte_id usado nos dados mas ausente em fontes.csv: {fonte}")
    for url in df["url"].to_list():
        if not str(url).startswith("https://"):
            erros.append(f"fontes.csv: URL fora de HTTPS: {url}")
    return erros


def validar_tudo() -> list[str]:
    """Valida todos os arquivos brutos. Retorna a lista de erros (vazia = OK)."""
    erros: list[str] = []
    manifest_path = RAW / "manifest.json"
    if not manifest_path.exists():
        return ["manifest.json ausente em data/raw/"]
    try:
        manifesto = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return [f"manifest.json inválido: {exc}"]
    for entrada in manifesto.get("arquivos", []):
        nome = entrada.get("arquivo", "")
        if nome not in OBRIGATORIOS:
            erros.append(f"manifest.json: arquivo desconhecido: {nome}")
            continue
        if (RAW / nome).exists() and entrada.get("linhas") is not None:
            if len(carregar_csv(nome)) != entrada["linhas"]:
                erros.append(f"{nome}: manifesto diz {entrada['linhas']} linhas, "
                             f"arquivo tem {len(carregar_csv(nome))}")
    fontes_usadas: set[str] = set()
    for nome in OBRIGATORIOS:
        try:
            df = carregar_csv(nome)
        except ErroValidacao as exc:
            erros.append(str(exc))
            continue
        erros.extend(validar_colunas_e_nulos(nome, df))
        if "fonte_id" in df.columns:
            fontes_usadas.update(str(v) for v in df["fonte_id"].to_list())
        if nome == "balancos.csv":
            erros.extend(validar_balancos(df))
        if nome in ("chuvas_mensais.csv", "eventos_extremos.csv"):
            erros.extend(validar_chuvas(df, nome))
        if nome == "mortes.csv":
            for valor in df["data"].to_list():
                if not _data_valida(valor):
                    erros.append(f"mortes.csv: data inválida: {valor}")
        if nome == "fontes.csv":
            erros.extend(validar_fontes(df, fontes_usadas))
    return erros
