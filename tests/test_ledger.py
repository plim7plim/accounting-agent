from decimal import Decimal

import pytest

from accounting_agent.tools.ledger import validar_lancamento


@pytest.mark.parametrize("valor_centavos", [1, 100, 250000])
def test_positive_integer_amount_preserves_balanced_postings(valor_centavos):
    lancamento = validar_lancamento(
        "4.1.2", "1.1.2", valor_centavos, "Aluguel", "Pagamento por transferência"
    )

    assert lancamento["partidas"] == [
        {
            "natureza": "debito",
            "conta": "4.1.2",
            "valor_centavos": valor_centavos,
            "nome": "Despesa com aluguel",
        },
        {
            "natureza": "credito",
            "conta": "1.1.2",
            "valor_centavos": valor_centavos,
            "nome": "Bancos conta movimento",
        },
    ]
    assert lancamento["totais_centavos"] == {
        "debito": valor_centavos,
        "credito": valor_centavos,
    }
    assert Decimal(lancamento["valor_reais"]) == Decimal(valor_centavos) / 100


@pytest.mark.parametrize(
    "valor_centavos",
    [
        True,
        False,
        1.0,
        1.5,
        "100",
        "",
        None,
        Decimal("100"),
        float("nan"),
        float("inf"),
        float("-inf"),
        0,
        -1,
    ],
)
def test_invalid_amount_is_rejected(valor_centavos):
    with pytest.raises(
        ValueError, match=r"^O valor em centavos deve ser um inteiro positivo\.$"
    ):
        validar_lancamento(
            "4.1.2", "1.1.2", valor_centavos, "Aluguel", "Pagamento por transferência"
        )
