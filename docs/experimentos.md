# Experimentos com o LLM

Atividade do slide 37 do curso do I2A2 Brasil. O objetivo é verificar se o agente classifica descrições fictícias e encaminha entradas ambíguas para revisão. As instruções enviadas ao modelo estão em [classification.py](../src/accounting_agent/skills/classification.py).

## Testes locais com respostas simuladas

| Descrição enviada | Resposta simulada | Categoria esperada | Categoria observada |
| --- | --- | --- | --- |
| Venda de mercadorias por R$ 1.200 | `RECEITA` | `RECEITA` | `RECEITA` |
| Pagamento do aluguel do escritório | `despesa` com espaço inicial e quebra de linha | `DESPESA` | `DESPESA` |
| Transferência sem histórico | `REVISAR` | `REVISAR` | `REVISAR` |
| Lançamento sem histórico | `Não tenho certeza.` | `REVISAR` | `REVISAR` |

Os casos acima estão em [test_classifier.py](../tests/test_classifier.py). O [teste da CLI](../tests/test_cli.py) cobre o fluxo da entrada até a saída com uma resposta HTTP simulada.

## Execução com um modelo real

**Status:** pendente. Nenhuma chamada foi enviada a um modelo real nesta entrega.

1. Configure o provedor e o modelo no `.env` conforme o [README](../README.md).
2. Na pasta do projeto, rode o comando abaixo com cada uma das três primeiras descrições da tabela.
3. Registre a categoria impressa, compare com a esperada e descreva divergências.

```powershell
.\.venv\Scripts\python.exe -m accounting_agent "Venda de mercadorias por R$ 1.200"
```

| Data | Provedor e modelo | Descrição fictícia | Categoria esperada | Saída observada | Observações |
| --- | --- | --- | --- | --- | --- |
| A preencher | A preencher | Venda de mercadorias por R$ 1.200 | `RECEITA` | Pendente | |
| A preencher | A preencher | Pagamento do aluguel do escritório | `DESPESA` | Pendente | |
| A preencher | A preencher | Transferência sem histórico | `REVISAR` | Pendente | |
