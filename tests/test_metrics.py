import json
from pathlib import Path

import polars as pl
import pytest

import chuvas_mg_dados.metrics as metrics
from chuvas_mg_dados.metrics import _float_finito, _gerado_em, _int, _ler, calcular_metricas

PUBLICADO = Path(__file__).resolve().parents[1] / "data" / "processed" / "metricas.json"


_CACHE: dict = {}


@pytest.fixture(scope="module")
def metricas():
    # Um cálculo por processo, inclusive quando ele falha: sem cachear
    # a exceção, o pytest re-tenta a fixture em cada teste e cada
    # mutante relê todos os CSVs 8 vezes até o timeout do mutmut.
    if "resultado" not in _CACHE:
        try:
            _CACHE["resultado"] = calcular_metricas()
        except BaseException as exc:  # noqa: BLE001 - relançada abaixo
            _CACHE["resultado"] = exc
    if isinstance(_CACHE["resultado"], BaseException):
        raise _CACHE["resultado"]
    return _CACHE["resultado"]


def test_ultimo_balanco(metricas):
    m = metricas
    assert m["ultimo_balanco"]["data_balanco"] == "2026-12-11"
    assert m["ultimo_balanco"]["municipios_emergencia"] == 70
    assert m["ultimo_balanco"]["mortes"] == 5
    assert m["mortes_total"] == 5


def test_crescimento_emergencia(metricas):
    m = metricas
    assert m["primeiro_balanco"]["municipios_emergencia"] == 16
    assert m["crescimento_emergencia_pct"] == 337.5


def test_zona_da_mata_lidera_regioes(metricas):
    m = metricas
    lista = m["municipios_emergencia_lista"]
    assert lista["data_balanco"] == "2026-11-18" and lista["total"] == 28
    assert lista["por_regiao"][0] == {"regiao": "Zona da Mata", "municipios": 9}
    assert sum(r["municipios"] for r in lista["por_regiao"]) == 28
    # chave datada derivada continua presente para compatibilidade
    assert m["municipios_emergencia_2026_11_18"] == 28


def test_juiz_de_fora_novembro_recorde(metricas):
    m = metricas
    jf = [
        c for c in m["chuvas_mensais"] if c["local"] == "Juiz de Fora" and c["periodo"] == "2026-11"
    ]
    bandeirantes = [c for c in jf if c["acumulado_mm"] == 451.8][0]
    assert bandeirantes["pct_da_normal"] == 191.3


def test_contagem_mais_que_dobro(metricas):
    m = metricas
    contagem = [c for c in m["chuvas_mensais"] if c["local"] == "Contagem"][0]
    assert contagem["pct_da_normal"] > 200
    # o maior % da normal do dataset é fevereiro/2026 em Juiz de Fora
    assert m["maior_pct_da_normal"]["local"] == "Juiz de Fora"
    assert m["maior_pct_da_normal"]["periodo"] == "2026-02"


def test_comparativo_anos(metricas):
    m = metricas
    valores = [c["municipios_emergencia"] for c in m["comparativo_anos"]]
    assert valores == [13, 37, 56]


def test_divergencias_registradas(metricas):
    m = metricas
    itens = {d["item"] for d in m["divergencias"]}
    assert "afetados_2026-12-01" in itens
    assert m["a_verificar_total"] == 10
    assert m["fontes_total"] == 24


# --- Frente H1 21/12: mutação nunca rodava (also_copy ausente) e os
# testes acima só conferiam recortes; a conferência exata do dict
# inteiro contra o JSON publicado mata os mutantes de cálculo.


def test_calcular_metricas_reproduz_json_publicado():
    # Chamada direta, sem fixture: o mutmut atribui cobertura por
    # teste e o cálculo dentro da fixture não é atribuído a nenhum,
    # deixando os mutantes de calcular_metricas sem teste.
    publicado = json.loads(PUBLICADO.read_text(encoding="utf-8"))
    assert calcular_metricas() == publicado


def test_int_fronteiras_exatas():
    assert _int(None) is None
    assert _int("0") == 0
    assert _int("70") == 70
    assert _int("-3") == -3
    assert _int("3.0") == 3
    assert _int(3.0) == 3
    for invalido in (True, False, "1.5", "nan", "inf", "-inf", "lixo", ""):
        with pytest.raises(ValueError, match="valor inteiro inválido"):
            _int(invalido)


def test_float_finito_fronteiras_exatas():
    assert _float_finito("0") == 0.0
    assert _float_finito("451.8") == 451.8
    assert _float_finito("-2.5") == -2.5
    for invalido in ("nan", "inf", "-inf"):
        with pytest.raises(ValueError, match="valor não finito no dataset"):
            _float_finito(invalido)


def test_ler_csv_tudo_texto(tmp_path, monkeypatch):
    (tmp_path / "x.csv").write_text("a,b\n1,2\n3,4\n", encoding="utf-8")
    monkeypatch.setattr(metrics, "RAW", tmp_path)
    assert _ler("x.csv").to_dicts() == [{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]


def test_gerado_em_do_manifesto(tmp_path, monkeypatch):
    monkeypatch.setattr(metrics, "RAW", tmp_path)
    fontes = pl.DataFrame({"data_acesso": ["2026-12-01", "2026-12-10"]})
    (tmp_path / "manifest.json").write_text('{"gerado_em": "2026-12-12"}', encoding="utf-8")
    assert _gerado_em(fontes) == "2026-12-12"


@pytest.mark.parametrize(
    "manifesto",
    [None, "{invalido", '{"gerado_em": 20261212}', '{"gerado_em": ""}', '{"outro": 1}'],
)
def test_gerado_em_fallback_maior_acesso(tmp_path, monkeypatch, manifesto):
    monkeypatch.setattr(metrics, "RAW", tmp_path)
    if manifesto is not None:
        (tmp_path / "manifest.json").write_text(manifesto, encoding="utf-8")
    fontes = pl.DataFrame({"data_acesso": ["2026-12-01", "2026-12-10", "2026-11-30"]})
    assert _gerado_em(fontes) == "2026-12-10"
    assert _gerado_em(pl.DataFrame({"data_acesso": []})) == "sem-data"


def test_salvar_metricas_bytes_e_caminho_exatos(tmp_path, monkeypatch):
    monkeypatch.setattr(metrics, "PROCESSED", tmp_path / "sub")
    caminho = metrics.salvar_metricas({"b": "ação", "a": 1})
    assert caminho == tmp_path / "sub" / "metricas.json"
    esperado = (
        json.dumps({"b": "ação", "a": 1}, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    assert caminho.read_text(encoding="utf-8") == esperado
