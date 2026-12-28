from decimal import Decimal

PLANO_DE_CONTAS = {
    "1.1.1": "Caixa",
    "1.1.2": "Bancos conta movimento",
    "1.1.3": "Clientes (duplicatas a receber)",
    "2.1.1": "Fornecedores",
    "3.1.1": "Receita de serviços",
    "4.1.1": "Despesa com material de escritório",
    "4.1.2": "Despesa com aluguel",
}


def validar_lancamento(debito, credito, valor_centavos, historico, justificativa):
    if type(valor_centavos) is not int or valor_centavos <= 0:
        raise ValueError("O valor em centavos deve ser um inteiro positivo.")
    if debito not in PLANO_DE_CONTAS or credito not in PLANO_DE_CONTAS:
        raise ValueError("Há uma conta fora do plano de contas.")
    if debito == credito:
        raise ValueError("Débito e crédito precisam usar contas diferentes.")
    if not historico.strip() or not justificativa.strip():
        raise ValueError("Informe histórico e justificativa.")
    partidas = [
        {"natureza": "debito", "conta": debito, "valor_centavos": valor_centavos},
        {"natureza": "credito", "conta": credito, "valor_centavos": valor_centavos},
    ]
    totais = {
        natureza: sum(p["valor_centavos"] for p in partidas if p["natureza"] == natureza)
        for natureza in ("debito", "credito")
    }
    if totais["debito"] != totais["credito"]:
        raise ValueError("Os totais de débito e crédito precisam ser iguais.")
    for partida in partidas:
        partida["nome"] = PLANO_DE_CONTAS[partida["conta"]]
    return {
        "partidas": partidas,
        "valor_reais": str(Decimal(valor_centavos) / 100),
        "historico": historico.strip(),
        "justificativa": justificativa.strip(),
        "totais_centavos": totais,
    }
