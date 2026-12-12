from chuvas_mg_dados.validate import OBRIGATORIOS, carregar_csv, validar_tudo


def test_dataset_valido():
    assert validar_tudo() == []


def test_todos_arquivos_presentes():
    for nome in OBRIGATORIOS:
        assert len(carregar_csv(nome)) > 0, nome


def test_balancos_mortes_monotonicas():
    df = carregar_csv("balancos.csv").sort("data_balanco")
    mortes = df["mortes"].cast(int).to_list() if False else [int(v) for v in df["mortes"]]
    assert mortes == sorted(mortes)
    assert mortes[-1] == 5


def test_municipios_18_11_batem_com_balanco():
    municipios = carregar_csv("municipios_emergencia.csv")
    balancos = carregar_csv("balancos.csv")
    linha = balancos.filter(balancos["data_balanco"] == "2026-11-18")
    assert len(municipios) == int(linha["municipios_emergencia"][0]) == 28


def test_a_verificar_nao_e_fato():
    df = carregar_csv("a_verificar.csv")
    assert set(df["status"].to_list()) <= {"A VERIFICAR", "DIVERGENCIA"}
    assert len(df) == 10
