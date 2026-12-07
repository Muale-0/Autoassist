from ferramentas.urgencia import classificar_urgencia


def test_sem_evidencias_e_inconclusivo():
    resultado = classificar_urgencia([], [], [], fontes_analisadas=0)
    assert resultado["rotulo"] == "INCONCLUSIVO"
    assert resultado["pode_rodar"] is True


def test_fontes_analisadas_sem_problema_e_sem_alerta():
    resultado = classificar_urgencia([], [], [], fontes_analisadas=2)
    assert resultado["rotulo"] == "SEM ALERTA"


def test_anomalia_critica_manda_parar_o_veiculo():
    anomalia = {"metrica": "temp_motor_c", "nivel": "critico"}
    resultado = classificar_urgencia([], [], [anomalia])
    assert resultado["rotulo"] == "CRITICA"
    assert resultado["pode_rodar"] is False


def test_anomalia_de_atencao_permite_rodar_com_cautela():
    anomalia = {"metrica": "rpm", "nivel": "atencao"}
    resultado = classificar_urgencia([], [], [anomalia])
    assert resultado["rotulo"] == "ATENCAO"
    assert resultado["pode_rodar"] is True


def test_luz_de_injecao_piscando_vira_critica():
    resultado = classificar_urgencia(["injecao_check_engine"], [], [], luz_piscando=True)
    assert resultado["nivel"] == 3
    assert any("PISCANDO" in motivo for motivo in resultado["motivos"])


def test_vale_o_nivel_mais_grave_entre_as_evidencias():
    anomalias = [{"metrica": "rpm", "nivel": "atencao"}, {"metrica": "temp_motor_c", "nivel": "critico"}]
    assert classificar_urgencia([], ["P0300"], anomalias)["nivel"] == 3
