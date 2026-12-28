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
