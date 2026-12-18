"""Validação dos dados brutos (camada Bronze → Silver).

Regras (nunca quebram por dado ruim — baseline A10):
- todo arquivo do manifesto existe, tem as colunas declaradas e o nº de
  linhas do manifesto;
- campos obrigatórios não são nulos nem vazios (campo opcional vazio
  significa "não publicado" — nunca vira zero);
- datas são ISO (YYYY-MM-DD) dentro da janela do estudo, em TODOS os
  arquivos (balanços, mortes, municípios, eventos, comparativo, alertas
  e fontes — publicação <= acesso);
- contagens são inteiros >= 0 em todos os arquivos; acumulados de chuva
  são números finitos > 0;
- sem linha duplicada nem chave duplicada (município+data, item, etc.);
- enums fechados: precisao, regiao, status de a_verificar;
- consistência entre arquivos: mortes.csv bate com o último balanço,
  municípios listados batem com o balanço da mesma data, comparativo
  bate com o balanço da data quando ela existe;
- toda fonte_id usada existe em fontes.csv e toda URL é HTTPS válida
  (host com domínio, sem credencial embutida);
- manifesto cobre exatamente os arquivos do contrato, com linhas
  inteiras — manifesto vazio ou parcial reprova;
- a_verificar.csv nunca é usado como fato (é registro de divergências).
"""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import polars as pl

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW = REPO_ROOT / "data" / "raw"

OBRIGATORIOS = {
    "balancos.csv": ["data_balanco", "municipios_emergencia", "mortes", "precisao", "fonte_id"],
    "mortes.csv": ["data", "municipio", "regiao", "circunstancia", "fonte_id"],
    "municipios_emergencia.csv": ["municipio", "regiao", "data_balanco", "fonte_id"],
    "chuvas_mensais.csv": ["local", "estacao", "periodo", "acumulado_mm", "observacao", "fonte_id"],
    "eventos_extremos.csv": ["data", "local", "descricao", "acumulado_mm", "janela", "fonte_id"],
    "comparativo_anos.csv": [
        "data_referencia",
        "municipios_emergencia",
        "desalojados",
        "desabrigados",
        "fonte_id",
    ],
    "alertas.csv": ["data", "orgao", "tipo", "abrangencia", "detalhe", "fonte_id"],
    "temporada_anterior.csv": ["item", "valor", "detalhe", "fonte_id"],
    "a_verificar.csv": ["item", "alegacao", "status", "fonte_consultada"],
    "fontes.csv": ["fonte_id", "titulo", "editor", "url", "data_publicacao", "data_acesso"],
}

DATA_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
JANELA = (date(2024, 1, 1), date(2026, 12, 31))
PRECISOES = {"aproximado", "exato"}
REGIOES = {
    "Alto Paranaíba",
    "Campo das Vertentes",
    "Central",
    "Jequitinhonha",
    "Metropolitana",
    "Noroeste de Minas",
    "Norte de Minas",
    "Oeste de Minas",
    "Sul de Minas",
    "Triângulo Mineiro",
    "Vale do Jequitinhonha",
    "Vale do Mucuri",
    "Vale do Rio Doce",
    "Zona da Mata",
}
STATUS_A_VERIFICAR = {"A VERIFICAR", "DIVERGENCIA"}
# Coluna de data por arquivo (contrato completo, não só balanços/mortes).
COLUNAS_DATA = {
    "balancos.csv": ["data_balanco"],
    "mortes.csv": ["data"],
    "municipios_emergencia.csv": ["data_balanco"],
    "eventos_extremos.csv": ["data"],
    "comparativo_anos.csv": ["data_referencia"],
    "alertas.csv": ["data"],
    "fontes.csv": ["data_publicacao", "data_acesso"],
}
# Chave natural por arquivo: duplicata reprova.
CHAVES = {
    "balancos.csv": ["data_balanco"],
    "mortes.csv": ["data", "municipio", "circunstancia"],
    "municipios_emergencia.csv": ["municipio", "data_balanco"],
    "chuvas_mensais.csv": ["local", "estacao", "periodo"],
    "eventos_extremos.csv": ["data", "local"],
    "comparativo_anos.csv": ["data_referencia"],
    "alertas.csv": ["data", "orgao", "tipo"],
    "temporada_anterior.csv": ["item"],
    "a_verificar.csv": ["item"],
    "fontes.csv": ["fonte_id"],
}
# Contagens inteiras >= 0 por arquivo.
COLUNAS_INTEIRAS = {
    "comparativo_anos.csv": ["municipios_emergencia", "desalojados", "desabrigados"],
    "temporada_anterior.csv": ["valor"],
}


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
    for coluna in [
        "municipios_emergencia",
        "eventos_adversos",
        "municipios_com_eventos",
        "mortes",
        "desalojados",
        "desabrigados",
        "afetados",
    ]:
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
    emerg = (
        df.sort("data_balanco")["municipios_emergencia"]
        .cast(pl.Int64, strict=False)
        .drop_nulls()
        .to_list()
    )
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


def _inteiros_validos(df: pl.DataFrame, nome: str, colunas: list[str]) -> list[str]:
    erros = []
    for coluna in colunas:
        if coluna not in df.columns:
            continue
        valores = df[coluna].cast(pl.Int64, strict=False)
        preenchidos = df[coluna].is_not_null()
        if (preenchidos & valores.is_null()).any():
            erros.append(f"{nome}: {coluna} não-inteiro")
        elif (valores.drop_nulls() < 0).any():
            erros.append(f"{nome}: {coluna} negativo")
    return erros


def validar_datas_e_chaves(nome: str, df: pl.DataFrame) -> list[str]:
    """Datas ISO na janela + linha/chave duplicada, para todo arquivo."""
    erros = []
    for coluna in COLUNAS_DATA.get(nome, []):
        if coluna not in df.columns:
            continue
        for valor in df[coluna].to_list():
            if not _data_valida(valor):
                erros.append(f"{nome}: {coluna} inválida: {valor}")
    if len(df) and df.is_duplicated().any():
        erros.append(f"{nome}: linha duplicada")
    chave = [c for c in CHAVES.get(nome, []) if c in df.columns]
    if chave and len(chave) == len(CHAVES.get(nome, [])) and len(df):
        if df.select(chave).is_duplicated().any():
            erros.append(f"{nome}: chave duplicada ({'+'.join(chave)})")
    return erros


def validar_enums(nome: str, df: pl.DataFrame) -> list[str]:
    erros = []
    if nome == "balancos.csv" and "precisao" in df.columns:
        for valor in sorted(set(df["precisao"].to_list())):
            if valor not in PRECISOES:
                erros.append(f"balancos.csv: precisao fora do enum: {valor}")
    if "regiao" in df.columns:
        for valor in sorted(set(str(v) for v in df["regiao"].to_list())):
            if valor not in REGIOES:
                erros.append(f"{nome}: regiao fora do enum: {valor}")
    if nome == "a_verificar.csv" and "status" in df.columns:
        for valor in sorted(set(df["status"].to_list())):
            if valor not in STATUS_A_VERIFICAR:
                erros.append(f"a_verificar.csv: status fora do enum: {valor}")
    if nome == "chuvas_mensais.csv" and "periodo" in df.columns:
        for valor in df["periodo"].to_list():
            if not re.match(r"^\d{4}-\d{2}([ -].*)?$", str(valor)):
                erros.append(f"chuvas_mensais.csv: periodo inválido: {valor}")
    return erros


def _int_ou_none(valor: object) -> int | None:
    if isinstance(valor, bool) or not isinstance(valor, (int, float, str)):
        return None
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def validar_cruzado(dfs: dict[str, pl.DataFrame]) -> list[str]:
    """Consistência entre arquivos — número que não bate reprova o build."""
    erros: list[str] = []
    balancos = dfs.get("balancos.csv")
    if balancos is None or not len(balancos):
        return erros
    ordenados = balancos.sort("data_balanco")
    por_data = {str(r["data_balanco"]): r for r in ordenados.iter_rows(named=True)}
    ultimo = ordenados.row(-1, named=True)
    mortes = dfs.get("mortes.csv")
    if mortes is not None:
        mortes_balanco_int = _int_ou_none(ultimo["mortes"])
        if mortes_balanco_int is not None and len(mortes) != mortes_balanco_int:
            erros.append(
                f"mortes.csv tem {len(mortes)} linhas, último balanço "
                f"({ultimo['data_balanco']}) diz {mortes_balanco_int} mortes"
            )
        if len(mortes) and "data" in mortes.columns:
            ultima_morte = max(str(v) for v in mortes["data"].to_list())
            if ultima_morte > str(ultimo["data_balanco"]):
                erros.append("mortes.csv: morte depois do último balanço")
    municipios = dfs.get("municipios_emergencia.csv")
    if municipios is not None and len(municipios) and "data_balanco" in municipios.columns:
        for data_balanco, grupo in municipios.group_by("data_balanco"):
            data_txt = str(data_balanco[0] if isinstance(data_balanco, tuple) else data_balanco)
            balanco = por_data.get(data_txt)
            if balanco is None:
                erros.append(
                    f"municipios_emergencia.csv: data {data_txt} sem balanço correspondente"
                )
            elif _int_ou_none(balanco["municipios_emergencia"]) is not None and len(
                grupo
            ) != _int_ou_none(balanco["municipios_emergencia"]):
                erros.append(
                    f"municipios_emergencia.csv: {len(grupo)} municípios em "
                    f"{data_txt}, balanço diz {balanco['municipios_emergencia']}"
                )
    comparativo = dfs.get("comparativo_anos.csv")
    if comparativo is not None:
        for r in comparativo.iter_rows(named=True):
            balanco = por_data.get(str(r["data_referencia"]))
            if balanco is None:
                continue
            for campo in ("municipios_emergencia", "desalojados", "desabrigados"):
                if (
                    _int_ou_none(r.get(campo)) is not None
                    and _int_ou_none(balanco.get(campo)) is not None
                ):
                    if _int_ou_none(r[campo]) != _int_ou_none(balanco[campo]):
                        erros.append(
                            f"comparativo_anos.csv: {campo} em {r['data_referencia']} "
                            f"({r[campo]}) != balanço ({balanco[campo]})"
                        )
    return erros


def validar_fontes(df: pl.DataFrame, usados: set[str]) -> list[str]:
    erros = []
    if "fonte_id" not in df.columns:
        return ["fontes.csv: coluna fonte_id ausente"]
    if df["fonte_id"].is_duplicated().any():
        erros.append("fontes.csv: fonte_id duplicado")
    declaradas = set(df["fonte_id"].to_list())
    for fonte in sorted(usados - declaradas):
        erros.append(f"fonte_id usado nos dados mas ausente em fontes.csv: {fonte}")
    if "url" in df.columns:
        for url in df["url"].to_list():
            texto = str(url)
            partes = urlparse(texto)
            if (
                partes.scheme != "https"
                or not partes.hostname
                or "." not in partes.hostname
                or partes.username
                or partes.password
                or any(c.isspace() for c in texto)
            ):
                erros.append(f"fontes.csv: URL HTTPS inválida: {url}")
    if "data_publicacao" in df.columns and "data_acesso" in df.columns:
        for r in df.iter_rows(named=True):
            if str(r["data_publicacao"]) > str(r["data_acesso"]):
                erros.append(
                    f"fontes.csv: {r['fonte_id']} publicado depois do acesso "
                    f"({r['data_publicacao']} > {r['data_acesso']})"
                )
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
    if not isinstance(manifesto, dict) or not isinstance(manifesto.get("arquivos"), list):
        return ["manifest.json: esperado objeto com lista 'arquivos'"]
    entradas = manifesto["arquivos"]
    if not entradas:
        erros.append("manifest.json: lista de arquivos vazia")
    nomes_manifesto: list[str] = []
    for entrada in entradas:
        if not isinstance(entrada, dict):
            erros.append("manifest.json: entrada não é objeto")
            continue
        nome = entrada.get("arquivo", "")
        nomes_manifesto.append(nome)
        if nome not in OBRIGATORIOS:
            erros.append(f"manifest.json: arquivo desconhecido: {nome}")
            continue
        linhas = entrada.get("linhas")
        if isinstance(linhas, bool) or not isinstance(linhas, int) or linhas < 0:
            erros.append(f"manifest.json: {nome} sem 'linhas' inteiro >= 0")
            continue
        if (RAW / nome).exists():
            try:
                reais = len(carregar_csv(nome))
            except ErroValidacao:
                continue  # erro de leitura já entra no laço principal
            if reais != linhas:
                erros.append(f"{nome}: manifesto diz {linhas} linhas, arquivo tem {reais}")
    if len(nomes_manifesto) != len(set(nomes_manifesto)):
        erros.append("manifest.json: arquivo repetido")
    faltando = sorted(set(OBRIGATORIOS) - set(nomes_manifesto))
    if faltando:
        erros.append(f"manifest.json: arquivos do contrato ausentes: {', '.join(faltando)}")
    fontes_usadas: set[str] = set()
    dfs: dict[str, pl.DataFrame] = {}
    for nome in OBRIGATORIOS:
        try:
            df = carregar_csv(nome)
        except ErroValidacao as exc:
            erros.append(str(exc))
            continue
        dfs[nome] = df
        erros.extend(validar_colunas_e_nulos(nome, df))
        erros.extend(validar_datas_e_chaves(nome, df))
        erros.extend(validar_enums(nome, df))
        erros.extend(_inteiros_validos(df, nome, COLUNAS_INTEIRAS.get(nome, [])))
        if "fonte_id" in df.columns:
            fontes_usadas.update(str(v) for v in df["fonte_id"].to_list())
        if nome == "balancos.csv" and "data_balanco" in df.columns:
            erros.extend(validar_balancos(df))
        if nome in ("chuvas_mensais.csv", "eventos_extremos.csv") and "acumulado_mm" in df.columns:
            erros.extend(validar_chuvas(df, nome))
        if nome == "fontes.csv":
            erros.extend(validar_fontes(df, fontes_usadas))
    erros.extend(validar_cruzado(dfs))
    return erros
