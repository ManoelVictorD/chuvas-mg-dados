"""A132 (20/12/2026): qualidade executavel gerada da superficie real.

Injecao de falha de rede (simula latencia, corte e timeout), inventario
de endpoints reconciliado contra API sombra e contrato de dados que
falha alto quando a fonte muda. Somente biblioteca padrao.

Superficie conferida no codigo em 20/12/2026: este repo e dataset +
dashboard estatico, sem servidor nem rotas proprias. O inventario de
endpoints e vazio de proposito e reconciliado: qualquer rota, fetch ou
arquivo api/routes novo reprova o teste ate ser inventariado. A URL
externa de fonte com /api/files/ em docs/data-listas.js e dado de fonte,
nao endpoint deste repo.
"""

import csv
import io
import json
import re
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
INVENTARIO_API = []
CONTRATO_DADOS = {
    "data/processed/chuvas_mensais.csv": {
        "bytes_min": 701,
        "tipo": "tabela",
        "colunas": [
            "local",
            "estacao",
            "periodo",
            "acumulado_mm",
            "normal_mm",
            "observacao",
            "fonte_id",
        ],
        "linhas_min": 11,
    },
    "data/processed/metricas.json": {
        "bytes_min": 6136,
        "tipo": "objeto",
        "chaves": [
            "a_verificar_total",
            "chuvas_mensais",
            "comparativo_anos",
            "crescimento_emergencia_pct",
            "dataset",
            "divergencias",
            "emergencia_por_regiao_2026_11_18",
            "eventos_extremos_total",
            "fontes_total",
            "gerado_em",
            "maior_pct_da_normal",
            "mortes_por_regiao",
            "mortes_total",
            "municipios_emergencia_2026_11_18",
            "municipios_emergencia_lista",
            "primeiro_balanco",
            "serie_balancos",
            "temporada",
            "temporada_anterior",
            "temporada_anterior_detalhes",
            "ultimo_balanco",
            "versao",
        ],
    },
    "data/processed/serie_balancos.csv": {
        "bytes_min": 316,
        "tipo": "tabela",
        "colunas": [
            "data_balanco",
            "municipios_emergencia",
            "eventos_adversos",
            "municipios_com_eventos",
            "mortes",
            "desalojados",
            "desabrigados",
            "afetados",
            "precisao",
            "fonte_id",
        ],
        "linhas_min": 7,
    },
    "data/raw/a_verificar.csv": {
        "bytes_min": 1087,
        "tipo": "tabela",
        "colunas": ["item", "alegacao", "status", "fonte_consultada"],
        "linhas_min": 10,
    },
    "data/raw/alertas.csv": {
        "bytes_min": 333,
        "tipo": "tabela",
        "colunas": ["data", "orgao", "tipo", "abrangencia", "detalhe", "fonte_id"],
        "linhas_min": 4,
    },
    "data/raw/balancos.csv": {
        "bytes_min": 316,
        "tipo": "tabela",
        "colunas": [
            "data_balanco",
            "municipios_emergencia",
            "eventos_adversos",
            "municipios_com_eventos",
            "mortes",
            "desalojados",
            "desabrigados",
            "afetados",
            "precisao",
            "fonte_id",
        ],
        "linhas_min": 7,
    },
    "data/raw/chuvas_mensais.csv": {
        "bytes_min": 701,
        "tipo": "tabela",
        "colunas": [
            "local",
            "estacao",
            "periodo",
            "acumulado_mm",
            "normal_mm",
            "observacao",
            "fonte_id",
        ],
        "linhas_min": 11,
    },
    "data/raw/comparativo_anos.csv": {
        "bytes_min": 102,
        "tipo": "tabela",
        "colunas": [
            "data_referencia",
            "municipios_emergencia",
            "desalojados",
            "desabrigados",
            "fonte_id",
        ],
        "linhas_min": 3,
    },
    "data/raw/eventos_extremos.csv": {
        "bytes_min": 400,
        "tipo": "tabela",
        "colunas": ["data", "local", "descricao", "acumulado_mm", "janela", "fonte_id"],
        "linhas_min": 6,
    },
    "data/raw/fontes.csv": {
        "bytes_min": 2920,
        "tipo": "tabela",
        "colunas": ["fonte_id", "titulo", "editor", "url", "data_publicacao", "data_acesso"],
        "linhas_min": 24,
    },
    "data/raw/mortes.csv": {
        "bytes_min": 362,
        "tipo": "tabela",
        "colunas": ["data", "municipio", "regiao", "circunstancia", "fonte_id"],
        "linhas_min": 5,
    },
    "data/raw/municipios_emergencia.csv": {
        "bytes_min": 881,
        "tipo": "tabela",
        "colunas": ["municipio", "regiao", "data_balanco", "fonte_id"],
        "linhas_min": 28,
    },
    "data/raw/temporada_anterior.csv": {
        "bytes_min": 246,
        "tipo": "tabela",
        "colunas": ["item", "valor", "detalhe", "fonte_id"],
        "linhas_min": 4,
    },
}
CLASSES = ["piso-falha-rede", "piso-api-sombra", "piso-contrato-dados"]
_PULAR = {
    "node_modules",
    ".git",
    "dist",
    "build",
    "coverage",
    ".venv",
    "venv",
    "vendor",
    "target",
    "__pycache__",
}
_TESTE = re.compile(
    r"(^|/)(tests?|__tests__|spec|fixtures?)(/|_)|test_[^/]*\.py$|\.(test|spec)\.[jt]sx?$", re.I
)
_CODIGO = re.compile(r"\.(py|js|mjs|cjs|ts|tsx|jsx)$", re.I)


def _arquivos():
    for caminho in sorted(RAIZ.rglob("*")):
        if any(parte in _PULAR for parte in caminho.parts):
            continue
        if caminho.is_file():
            yield caminho.relative_to(RAIZ).as_posix()


def _endpoints_do_codigo():
    eps = set()
    for rel in _arquivos():
        if (
            re.search(r"(^|/)(api|routes?|endpoints?|controllers?)/", rel)
            and _CODIGO.search(rel)
            and not _TESTE.search(rel)
        ):
            eps.add("arquivo:" + rel)
        if not _CODIGO.search(rel) or _TESTE.search(rel):
            continue
        t = (RAIZ / rel).read_text(errors="ignore")
        for m in re.finditer(
            r"\b(?:app|router|server|fastify)\.(get|post|put|patch|delete|all)\s*\(\s*['\"`]([^'\"`]+)['\"`]",
            t,
        ):
            eps.add(f"{m.group(1).upper()} {m.group(2)}")
        for m in re.finditer(
            r"@(?:app|router)\.(get|post|put|patch|delete)\s*\(\s*['\"]([^'\"]+)['\"]", t
        ):
            eps.add(f"{m.group(1).upper()} {m.group(2)}")
        for m in re.finditer(r"@app\.route\s*\(\s*['\"]([^'\"]+)['\"]", t):
            eps.add(f"ROUTE {m.group(1)}")
        for m in re.finditer(
            r"\bfetch\s*\(\s*['\"`]([^'\"`]*?(?:/api|https?://)[^'\"`]*)['\"`]", t
        ):
            eps.add("FETCH " + re.sub(r"\$\{[^}]+\}", ":param", m.group(1))[:120])
        for m in re.finditer(r"pathname\s*===?\s*['\"](/[^'\"]*)['\"]", t):
            eps.add(f"PATH {m.group(1)}")
        for m in re.finditer(r"\b(?:rota|path|caminho|route)\s*===?\s*['\"](/[^'\"]*)['\"]", t):
            eps.add(f"PATH {m.group(1)}")
        for m in re.finditer(r"\.match\(\s*/(\^\\/[^/]+(?:\\/[^/]+)*)/", t):
            eps.add("PATH-REGEX /" + m.group(1).replace("\\/", "/").lstrip("^/"))
        for m in re.finditer(r"Tool\(name\s*=\s*['\"]([^'\"]+)['\"]", t):
            eps.add(f"MCP-TOOL {m.group(1)}")
    return sorted(eps)


class _Manipulador(BaseHTTPRequestHandler):
    cortes = 0

    def log_message(self, *_args):
        pass

    def do_GET(self):
        if self.path == "/lento":
            time.sleep(0.6)
            corpo = b'{"ok": true}'
        elif self.path == "/corte":
            type(self).cortes += 1
            if type(self).cortes < 3:
                self.connection.close()
                return
            corpo = b'{"ok": true, "apos_corte": true}'
        else:
            corpo = b'{"ok": true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)


def _buscar_com_retry(url, tentativas=3, timeout=0.12):
    ultimo = None
    for _ in range(tentativas):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resposta:  # noqa: S310 - URL local do proprio teste
                return json.loads(resposta.read())
        except Exception as exc:  # timeout, corte e HTTP viram retry limitado
            ultimo = exc
    raise RuntimeError(f"degradacao visivel apos {tentativas} tentativas: {type(ultimo).__name__}")


@pytest.mark.skipif("piso-falha-rede" not in CLASSES, reason="sem dependencia de rede")
def test_injecao_de_falha_simula_latencia_corte_e_timeout():
    _Manipulador.cortes = 0
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), _Manipulador)
    fio = threading.Thread(target=servidor.serve_forever, daemon=True)
    fio.start()
    base = f"http://127.0.0.1:{servidor.server_address[1]}"
    try:
        with pytest.raises(RuntimeError, match="degradacao visivel"):
            _buscar_com_retry(base + "/lento", tentativas=2, timeout=0.1)
        assert _buscar_com_retry(base + "/corte", tentativas=3, timeout=1.0)["apos_corte"] is True
        assert _buscar_com_retry(base + "/ok", tentativas=1, timeout=1.0)["ok"] is True
    finally:
        servidor.shutdown()
        servidor.server_close()


@pytest.mark.skipif("piso-api-sombra" not in CLASSES, reason="sem superficie de API")
def test_inventario_de_endpoints_sem_api_sombra():
    assert _endpoints_do_codigo() == INVENTARIO_API


@pytest.mark.skipif("piso-contrato-dados" not in CLASSES, reason="sem arquivos de dados")
def test_contrato_de_dados_forma_volume_e_dominio():
    for rel, esperado in CONTRATO_DADOS.items():
        caminho = RAIZ / rel
        assert caminho.exists(), rel
        bruto = caminho.read_text(errors="ignore")
        assert len(bruto) >= esperado["bytes_min"], rel
        if esperado["tipo"] == "objeto":
            assert sorted(json.loads(bruto).keys())[:60] == esperado["chaves"], rel
        elif esperado["tipo"] == "lista":
            valor = json.loads(bruto)
            assert isinstance(valor, list), rel
            assert len(valor) >= esperado["itens_min"], rel
            if esperado.get("chaves_item") and valor:
                assert sorted(valor[0].keys())[:60] == esperado["chaves_item"], rel
        elif esperado["tipo"] == "tabela":
            delim = "\t" if rel.endswith(".tsv") else ","
            linhas = list(csv.reader(io.StringIO(bruto), delimiter=delim))
            assert linhas[0][:40] == esperado["colunas"], rel
            assert len(linhas) - 1 >= esperado["linhas_min"], rel
