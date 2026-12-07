from ferramentas.base_conhecimento import consultar_codigo_dtc, consultar_luz_painel, extrair_codigos_dtc


def test_extrai_codigos_do_texto_sem_repetir():
    texto = "O scanner mostrou p0300 e depois P0301, e de novo P0300."
    assert extrair_codigos_dtc(texto) == ["P0300", "P0301"]


def test_texto_sem_codigo_devolve_lista_vazia():
    assert extrair_codigos_dtc("O carro esta fazendo barulho") == []
    assert extrair_codigos_dtc("") == []


def test_consulta_codigo_conhecido():
    info = consultar_codigo_dtc("p0300")
    assert info["encontrado"] is True
    assert info["codigo"] == "P0300"


def test_codigo_valido_fora_da_base():
    info = consultar_codigo_dtc("P0999")
    assert info["encontrado"] is False
    assert "fora da base" in info["mensagem"]


def test_codigo_com_formato_invalido():
    info = consultar_codigo_dtc("XYZ")
    assert info["encontrado"] is False
    assert "Formato invalido" in info["mensagem"]


def test_consulta_luz_por_nome_com_acento_e_espacos():
    info = consultar_luz_painel("Pressão Óleo")
    assert info["encontrado"] is True
    assert info["chave"] == "pressao_oleo"


def test_luz_desconhecida_lista_as_opcoes():
    info = consultar_luz_painel("luz do teto")
    assert info["encontrado"] is False
    assert "bateria" in info["luzes_disponiveis"]
