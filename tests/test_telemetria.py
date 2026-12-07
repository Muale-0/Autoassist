from pathlib import Path

import pytest

from ferramentas.telemetria import TelemetriaInvalida, analisar_telemetria, carregar_csv

EXEMPLOS = Path(__file__).resolve().parent.parent / "exemplos"


def analisar(nome_arquivo):
    return analisar_telemetria(carregar_csv((EXEMPLOS / nome_arquivo).read_bytes()))


def metricas_com_anomalia(resultado):
    return {(a["metrica"], a["nivel"]) for a in resultado["anomalias"]}


def test_telemetria_normal_nao_tem_anomalias():
    assert analisar("telemetria_normal.csv")["anomalias"] == []


def test_detecta_superaquecimento_critico():
    resultado = analisar("telemetria_superaquecimento.csv")
    assert ("temp_motor_c", "critico") in metricas_com_anomalia(resultado)
    assert resultado["estatisticas"]["temp_motor_c"]["tendencia_c_por_min"] > 0


def test_detecta_oscilacao_de_rpm_na_marcha_lenta():
    assert ("rpm", "atencao") in metricas_com_anomalia(analisar("telemetria_falha_ignicao.csv"))


def test_detecta_queda_de_tensao_da_bateria():
    assert ("tensao_bateria_v", "critico") in metricas_com_anomalia(analisar("telemetria_bateria.csv"))


def test_aceita_nomes_de_coluna_alternativos_e_ponto_e_virgula():
    linhas = ["time;speed;rpm;temperatura"] + [f"{i};0;800;90" for i in range(6)]
    df = carregar_csv("\n".join(linhas).encode())
    assert list(df.columns) == ["tempo_s", "velocidade_kmh", "rpm", "temp_motor_c"]


def test_recusa_csv_com_colunas_erradas():
    with pytest.raises(TelemetriaInvalida, match="pelo menos 2 colunas"):
        carregar_csv((EXEMPLOS / "telemetria_invalida.csv").read_bytes())


def test_recusa_csv_vazio():
    with pytest.raises(TelemetriaInvalida, match="vazio"):
        carregar_csv(b"   ")


def test_recusa_csv_com_poucas_leituras():
    csv = b"rpm,temp_motor_c\n800,90\n810,91\n"
    with pytest.raises(TelemetriaInvalida, match="menos de 5"):
        carregar_csv(csv)
