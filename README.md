# 🚗 AutoAssist IA

**Assistente automotivo multimodal com vários agentes de IA.** O usuário descreve o problema do carro e pode enviar uma foto do painel, um áudio e a telemetria OBD-II em CSV. Um agente orquestrador decide quais especialistas acionar, eles trocam informações por um contexto compartilhado, e o sistema entrega **uma única resposta** com nível de urgência, causas prováveis e próximos passos.

🔗 **[Testar a aplicação](https://autoassist-ia.streamlit.app/)** (funciona sem chave de API, no modo offline; para usar visão e áudio, cole sua chave do Gemini na barra lateral)

> ⏳ O app está hospedado no plano gratuito do Streamlit e "dorme" quando fica sem uso. Se aparecer a tela de ativação, clique no botão para acordá-lo e aguarde cerca de 1 minuto.

![CI](https://github.com/Muale-0/Autoassist/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-8E75B2?style=flat&logo=googlegemini&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat&logo=pandas&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)

## Telas

| Entrada do problema | Diagnóstico com urgência |
| --- | --- |
| ![Cenário carregado com texto, foto do painel e telemetria](docs/entrada.png) | ![Resposta com urgência crítica e gráfico da telemetria](docs/diagnostico.png) |

**Registro do fluxo entre os agentes**

![Log mostrando a ordem em que os agentes e as ferramentas foram acionados](docs/fluxo.png)

## Destaques

- **Entrada multimodal:** texto, foto do painel, áudio (comando de voz ou ruído do motor) e telemetria OBD-II em CSV.
- **Orquestrador + 5 agentes especialistas:** Visão, Áudio, Telemetria, Mecânico e Revisor, que consolida a resposta final.
- **Contexto compartilhado (blackboard):** a saída de um agente alimenta o próximo.
- **Function calling:** o modelo consulta ferramentas locais para luzes do painel e códigos de falha (DTC), em vez de inventar a resposta.
- **Segurança fora do LLM:** a decisão "posso continuar rodando?" é calculada por regras a partir das evidências, e o Revisor usa essa regra como trava sobre o texto gerado.
- **Cálculos em Python, não no LLM:** estatísticas e anomalias da telemetria são feitas com pandas e NumPy.
- **Modo offline:** sem chave de API, o sistema continua funcionando com regras e ferramentas locais, e avisa o que deixou de analisar.
- **Tratamento de erros:** imagem corrompida ou que não é de painel, CSV inválido, áudio vazio, falha da API e pedidos fora do escopo.
- **Fluxo auditável:** cada etapa fica registrada (`[INPUT]`, `[ORCHESTRATOR]`, `[ROUTING]`, `[TOOL]`, `[REVIEW]`, `[FINAL]`, `[ERRO]`).

## Arquitetura

![Arquitetura](docs/arquitetura.png)

## Como executar

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python gerar_exemplos.py                             # (re)gera imagens e CSVs de exemplo

# chave gratuita em https://aistudio.google.com/apikey
export GEMINI_API_KEY="sua_chave"                    # Windows PowerShell: $env:GEMINI_API_KEY="sua_chave"

streamlit run app.py                                 # interface web
```

Na interface: escolha um cenário na barra lateral → **Carregar cenário** → **Analisar**. Ou envie seus próprios arquivos (fotos reais de painel funcionam melhor que as imagens sintéticas).

Pelo terminal:

```bash
python executar_cli.py --cenario 1
python executar_cli.py --texto "O carro esta tremendo, codigo P0301" --csv exemplos/telemetria_falha_ignicao.csv
python executar_cli.py --cenario 2 --offline         # força o modo sem IA (fallback por regras)
```

**Sem chave de API**, o sistema roda em **modo offline**: Visão e Áudio ficam indisponíveis (isso aparece no log e nas limitações da resposta), e os demais agentes usam regras e ferramentas locais.

## Testes

```bash
pip install pytest
pytest
```

São 28 testes automatizados que cobrem a base de conhecimento (códigos DTC e luzes do painel), a leitura e análise da telemetria, a classificação de urgência e os cenários completos de ponta a ponta, rodando em modo offline. A cada push, o **GitHub Actions** roda todos eles.

## Cenários prontos (`cenarios.py`)

1. **Superaquecimento:** foto com luz de temperatura + CSV com temperatura subindo → urgência CRÍTICA, confirmada por duas fontes.
2. **Falha de ignição:** texto com código P0300 + CSV com RPM oscilando + luz de injeção → ATENÇÃO.
3. **Bateria/alternador:** luz da bateria + tensão caindo.
4. **Tratamento de erro:** imagem corrompida + CSV com colunas erradas → descarta, avisa e responde INCONCLUSIVO.
5. **Divergência:** luz de temperatura na foto, mas telemetria normal → o Revisor aponta a divergência.
6. **Fora do escopo:** pergunta não automotiva → o orquestrador não aciona especialistas.

## Formato do CSV de telemetria

Colunas reconhecidas (mínimo de 2 métricas e 5 linhas): `tempo_s, velocidade_kmh, rpm, temp_motor_c, tensao_bateria_v, pressao_oleo_bar`. Nomes alternativos como `speed`, `voltage` e `coolant_temp` também são aceitos.

## Estrutura

```
app.py               interface Streamlit
executar_cli.py      execução pelo terminal
cenarios.py          cenários de demonstração
gerar_exemplos.py    gera imagens/CSVs de exemplo
agentes/             orquestrador + agentes especializados
ferramentas/         funções externas ao LLM (base de conhecimento, telemetria, urgência)
nucleo/              contexto compartilhado, registro do fluxo, cliente Gemini
dados/               base de conhecimento (JSON)
exemplos/            arquivos de entrada de exemplo
tests/               testes automatizados (pytest)
docs/                diagrama da arquitetura e capturas de tela
```

## Contexto acadêmico

Projeto individual do Checkpoint 6 da FIAP (Desenvolvimento de Sistemas, turma 1TDSPH).

| Requisito | Implementação |
|---|---|
| Entrada multimodal | texto, imagem, áudio e dados CSV (`agentes/orquestrador.py → perceber`) |
| Agente orquestrador | `agentes/orquestrador.py`: percebe, interpreta a intenção, planeja a rota e coordena |
| ≥ 2 agentes especializados | Vision (`visao.py`), Audio (`audio.py`), Data (`telemetria.py`), Specialist/Mecânico (`mecanico.py`), Reviewer (`revisor.py`) |
| Compartilhamento de contexto | `nucleo/contexto.py`: objeto `Contexto` (blackboard) lido e escrito por todos |
| Ferramenta / função | `analisar_telemetria`, `consultar_luz_painel`, `consultar_codigo_dtc` (via *function calling*), `classificar_urgencia` |
| Resposta consolidada | `agentes/revisor.py` |
| Registro do fluxo | `RegistroFluxo`, com as linhas `[INPUT] [ORCHESTRATOR] [ROUTING] [TOOL] [REVIEW] [FINAL] [ERRO]` |
| Tratamento de erro | imagem corrompida, imagem que não é painel, CSV inválido, áudio vazio, falha ou ausência da API (modo offline), pedido fora do escopo, nenhuma entrada |

## Autor

**Murilo Martins de Campos** · [GitHub](https://github.com/Muale-0) · [LinkedIn](https://www.linkedin.com/in/murilo-martins-de-campos-573727410/) · [Portfólio](https://muale-0.github.io)

> Protótipo acadêmico. Não substitui a avaliação de um mecânico.
