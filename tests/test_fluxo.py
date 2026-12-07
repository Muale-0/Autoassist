"""Testes de ponta a ponta: rodam os cenarios prontos no modo offline (sem chamar a API)."""
from pathlib import Path

import pytest

from agentes.orquestrador import Orquestrador
from cenarios import CENARIOS
from nucleo.contexto import RegistroFluxo
from nucleo.llm import LLM

RAIZ = Path(__file__).resolve().parent.parent


def executar_cenario(numero):
    cenario = CENARIOS[numero - 1]
    llm = LLM(api_key="")
    llm.disponivel, llm.motivo_indisponivel = False, "modo offline (teste)"
    registro = RegistroFluxo()
    imagem = (RAIZ / cenario["imagem"]).read_bytes() if cenario.get("imagem") else None
    csv = (RAIZ / cenario["csv"]).read_bytes() if cenario.get("csv") else None
    ctx = Orquestrador(llm, registro).executar(
        cenario["texto"], (imagem, "image/png") if imagem else None, None, csv
    )
    return ctx, [evento.etapa for evento in registro.eventos]


@pytest.mark.parametrize(
    ("numero", "urgencia_esperada"),
    [(1, "CRITICA"), (2, "ATENCAO"), (3, "CRITICA"), (4, "INCONCLUSIVO"), (5, "SEM ALERTA")],
)
def test_cenarios_de_diagnostico(numero, urgencia_esperada):
    ctx, etapas = executar_cenario(numero)
    assert ctx.urgencia["rotulo"] == urgencia_esperada
    assert ctx.resposta_final
    assert "INPUT" in etapas and etapas[-1] == "FINAL"


def test_entradas_invalidas_sao_registradas_como_erro_e_descartadas():
    ctx, etapas = executar_cenario(4)
    assert etapas.count("ERRO") == 2
    assert "telemetria" not in ctx.resultados


def test_pedido_fora_do_escopo_nao_aciona_especialistas():
    ctx, _ = executar_cenario(6)
    assert ctx.intencao["intencao"] == "fora_do_escopo"
    assert ctx.resultados == {}
    assert "Fora do escopo" in ctx.resposta_final
