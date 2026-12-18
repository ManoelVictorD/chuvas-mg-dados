from chuvas_mg_dados.metrics import calcular_metricas


def test_ultimo_balanco():
    m = calcular_metricas()
    assert m["ultimo_balanco"]["data_balanco"] == "2026-12-11"
    assert m["ultimo_balanco"]["municipios_emergencia"] == 70
    assert m["ultimo_balanco"]["mortes"] == 5
    assert m["mortes_total"] == 5


def test_crescimento_emergencia():
    m = calcular_metricas()
    assert m["primeiro_balanco"]["municipios_emergencia"] == 16
    assert m["crescimento_emergencia_pct"] == 337.5


def test_zona_da_mata_lidera_regioes():
    m = calcular_metricas()
    lista = m["municipios_emergencia_lista"]
    assert lista["data_balanco"] == "2026-11-18" and lista["total"] == 28
    assert lista["por_regiao"][0] == {"regiao": "Zona da Mata", "municipios": 9}
    assert sum(r["municipios"] for r in lista["por_regiao"]) == 28
    # chave datada derivada continua presente para compatibilidade
    assert m["municipios_emergencia_2026_11_18"] == 28


def test_juiz_de_fora_novembro_recorde():
    m = calcular_metricas()
    jf = [
        c for c in m["chuvas_mensais"] if c["local"] == "Juiz de Fora" and c["periodo"] == "2026-11"
    ]
    bandeirantes = [c for c in jf if c["acumulado_mm"] == 451.8][0]
    assert bandeirantes["pct_da_normal"] == 191.3


def test_contagem_mais_que_dobro():
    m = calcular_metricas()
    contagem = [c for c in m["chuvas_mensais"] if c["local"] == "Contagem"][0]
    assert contagem["pct_da_normal"] > 200
    # o maior % da normal do dataset é fevereiro/2026 em Juiz de Fora
    assert m["maior_pct_da_normal"]["local"] == "Juiz de Fora"
    assert m["maior_pct_da_normal"]["periodo"] == "2026-02"


def test_comparativo_anos():
    m = calcular_metricas()
    valores = [c["municipios_emergencia"] for c in m["comparativo_anos"]]
    assert valores == [13, 37, 56]


def test_divergencias_registradas():
    m = calcular_metricas()
    itens = {d["item"] for d in m["divergencias"]}
    assert "afetados_2026-12-01" in itens
    assert m["a_verificar_total"] == 10
    assert m["fontes_total"] == 24
