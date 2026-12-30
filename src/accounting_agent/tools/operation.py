import re
from decimal import Decimal

from accounting_agent.tools.ledger import PLANO_DE_CONTAS


def validar_operacao(texto, debito, credito, valor):
    """Verifica operações simples do catálogo com um único meio de pagamento."""
    texto = texto.casefold()
    valores = re.findall(r"r\$\s*([\d.]+,\d{2})(?!\d)", texto)
    if len(valores) == 1:
        esperado = int(Decimal(valores[0].replace(".", "").replace(",", ".")) * 100)
        if valor != esperado:
            raise ValueError(f"Valor divergente. Use {esperado} centavos.")

    pagamento = re.search(r"\b(pagamento|paguei|pago|paga|compra)\b", texto)
    recebimento = re.search(r"\b(recebimento|recebi|recebido)\b", texto)
    if bool(pagamento) == bool(recebimento):
        return
    meios = {
        "Bancos conta movimento": r"transferência bancária|pelo banco|conta bancária|\bpix\b",
        "Caixa": r"em dinheiro|em espécie",
    }
    nomes = [nome for nome, padrao in meios.items() if re.search(padrao, texto)]
    if len(nomes) > 1:
        raise ValueError("Meios de pagamento conflitantes. Revise a descrição.")
    requisitos = {}
    if nomes:
        requisitos["credito" if pagamento else "debito"] = nomes[0]
    if pagamento:
        despesas = [
            nome
            for nome in PLANO_DE_CONTAS.values()
            if nome.startswith("Despesa com ") and nome.removeprefix("Despesa com ") in texto
        ]
        if len(despesas) == 1:
            requisitos["debito"] = despesas[0]
    elif "duplicata" in texto:
        requisitos["credito"] = "Clientes (duplicatas a receber)"

    erros = []
    for campo, codigo in (("debito", debito), ("credito", credito)):
        if campo in requisitos and PLANO_DE_CONTAS.get(codigo) != requisitos[campo]:
            correto = next(k for k, v in PLANO_DE_CONTAS.items() if v == requisitos[campo])
            erros.append(
                f"{campo} incompatível com a operação. Use {correto} ({requisitos[campo]})"
            )
    if erros:
        raise ValueError(". ".join(erros))
