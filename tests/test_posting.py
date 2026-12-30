import json
from types import SimpleNamespace

import pytest
from langchain_core.messages import AIMessage

from accounting_agent.agents.posting import executar


class SimulatedModel:
    def __init__(self, responses):
        self.responses = iter(responses)

    def with_structured_output(self, schema):
        return SimpleNamespace(invoke=lambda messages: schema(etapas=[
            "Consultar o plano de contas", "Registrar o lançamento",
        ]))

    def bind_tools(self, tools, **kwargs):
        return self

    def invoke(self, messages):
        return next(self.responses)


def tool_response(name, args, call_id):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": call_id}])


@pytest.mark.parametrize("invalid_amount", [True, False, 1.0, 1.5, "100", 0, -1])
def test_agent_rejects_invalid_amount_and_allows_correction(invalid_amount, capsys):
    arguments = {
        "debito": "4.1.2",
        "credito": "1.1.2",
        "valor_centavos": 250000,
        "historico": "Pagamento do aluguel fictício",
        "justificativa": "Despesa paga por transferência bancária",
    }
    model = SimulatedModel([
        tool_response("consultar_plano_de_contas", {}, "consulta"),
        tool_response("registrar_lancamento", {
            **arguments, "valor_centavos": invalid_amount,
        }, "invalido"),
        tool_response("registrar_lancamento", arguments, "corrigido"),
    ])

    result = executar(model, "Pagamento fictício de aluguel de R$ 2.500,00 pelo banco")

    assert result["totais_centavos"] == {"debito": 250000, "credito": 250000}
    events = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    returns = [event for event in events if event["evento"] == "retorno"]
    assert [event["status"] for event in returns] == ["success", "error", "success"]
    assert "erro" in returns[1]["saida"]
    final_entries = [event for event in events if event["evento"] == "lancamento_final"]
    assert len(final_entries) == 1
    assert final_entries[0]["totais_centavos"] == result["totais_centavos"]


@pytest.mark.parametrize("erro", [
    {"credito": "1.1.1"},
    {"debito": "4.1.1"},
    {"valor_centavos": 2500},
])
def test_corrige_partida_equilibrada_mas_incompativel(erro, capsys):
    args = dict(debito="4.1.2", credito="1.1.2", valor_centavos=250000,
                historico="Aluguel", justificativa="Pagamento bancário")
    modelo = SimulatedModel([
        tool_response("consultar_plano_de_contas", {}, "consulta"),
        tool_response("registrar_lancamento", {**args, **erro}, "erro"),
        tool_response("registrar_lancamento", args, "correcao"),
    ])
    resultado = executar(modelo, "Pagamento de aluguel por transferência bancária de R$ 2.500,00")
    eventos = [json.loads(linha) for linha in capsys.readouterr().out.splitlines()]
    assert [e["status"] for e in eventos if e["evento"] == "retorno"] == [
        "success", "error", "success"
    ]
    assert sum(e["evento"] == "lancamento_final" for e in eventos) == 1
    assert resultado["partidas"][1]["conta"] == "1.1.2"


@pytest.mark.parametrize(("texto", "debito", "credito", "valor"), [
    ("Compra de material de escritório em dinheiro por R$ 480,00", "4.1.1", "1.1.1", 48000),
    ("Recebimento de duplicata na conta bancária por R$ 1.200,00", "1.1.2", "1.1.3", 120000),
])
def test_outros_meios_e_sentidos(texto, debito, credito, valor):
    from accounting_agent.tools.operation import validar_operacao

    validar_operacao(texto, debito, credito, valor)
    with pytest.raises(ValueError):
        validar_operacao(texto, credito, debito, valor)


def test_resposta_textual_nao_registra_e_respeita_limite(capsys):
    from accounting_agent.agents.posting import LIMITE_ITERACOES

    modelo = SimulatedModel([AIMessage(content="Vou consultar.")] * LIMITE_ITERACOES)
    with pytest.raises(RuntimeError, match="Limite"):
        executar(modelo, "Pagamento de aluguel")
    saida = capsys.readouterr().out
    assert saida.count('"sem_chamada"') == LIMITE_ITERACOES
    assert "lancamento_final" not in saida
