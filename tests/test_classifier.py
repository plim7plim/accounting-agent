import pytest

from accounting_agent.agents.classifier import classify


@pytest.mark.parametrize(
    ("description", "simulated_response", "expected"),
    [
        ("Venda de mercadorias por R$ 1.200", "RECEITA", "RECEITA"),
        ("Pagamento do aluguel do escritório", " despesa\n", "DESPESA"),
        ("Transferência sem histórico", "REVISAR", "REVISAR"),
        ("Lançamento sem histórico", "Não tenho certeza.", "REVISAR"),
    ],
)
def test_classification(description, simulated_response, expected):
    def fake_llm(instructions, received_description):
        assert "RECEITA, DESPESA ou REVISAR" in instructions
        assert received_description == description
        return simulated_response

    assert classify(description, fake_llm) == expected


def test_blank_description():
    def fake_llm(*args):
        pytest.fail("Descrição em branco não deve chegar ao LLM.")

    with pytest.raises(ValueError, match="descrição"):
        classify("   ", fake_llm)
