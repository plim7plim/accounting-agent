# AccountingAgent 0.4 | Planejamento e execução
Engenharia de Agentes de IA em Produção · I2A2 Brasil · Ciclo 1

## 1. Identificação
plim7plim

[Repositório](https://github.com/plim7plim/accounting-agent) · [Código avaliado · e51f090](https://github.com/plim7plim/accounting-agent/commit/e51f090aa3f2c15564c47ea669fc385e84b489d5)

## 2. Operação A
> Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.

O pagamento reconhece a despesa de aluguel e reduz o saldo bancário. O resultado esperado é um débito em 4.1.2 e um crédito em 1.1.2 pelo mesmo valor.

## 3. Plano gerado pelo modelo
1. consultar o plano de contas
2. identificar as contas
3. registrar o lançamento

O agente pede uma lista estruturada antes de executar qualquer ferramenta. A consulta vem antes do registro porque o agente precisa identificar os códigos disponíveis. Se os argumentos forem inválidos, a ferramenta devolve o erro ao modelo para que ele possa corrigir a chamada.

## 4. Execução
O modo `--lancamento` usa o Qwen3-1.7B Q4_K_M localmente via llama.cpp e LangChain. O modelo recebe a operação e o plano e chama por function calling a ferramenta disponível em cada etapa.

- `consultar_plano_de_contas` não recebe argumentos e devolve o catálogo de códigos e nomes.
- `registrar_lancamento` recebe débito, crédito, valor inteiro em centavos, histórico e justificativa. Devolve as partidas e os totais ou um erro.

O fluxo encerra no primeiro lançamento validado. Se o modelo responder sem chamar a ferramenta, o agente pede uma nova chamada. Após seis iterações sem registro válido, o programa sinaliza falha.

## 5. Resultado observado
| Partida | Conta | Valor |
|---|---|---:|
| Débito | 4.1.2 · Despesa com aluguel | R$ 2.500,00 |
| Crédito | 1.1.2 · Bancos conta movimento | R$ 2.500,00 |

**Histórico do modelo** — Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.

**Justificativa do modelo** — Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.

O programa verificou contas distintas e cadastradas, valor inteiro positivo, textos preenchidos e igualdade dos totais. A conferência com a operação A confirmou os códigos e os 250.000 centavos em cada partida.

## 6. Evidência de execução
Saída da execução selecionada, em JSONL. A suíte automatizada também passou nos 37 testes.

~~~jsonl
{"evento": "plano", "etapas": ["consultar o plano de contas", "identificar as contas", "registrar o lançamento"]}
{"evento": "chamada", "iteracao": 1, "ferramenta": "consultar_plano_de_contas", "entrada": {}}
{"evento": "retorno", "ferramenta": "consultar_plano_de_contas", "status": "success", "saida": {"1.1.1": "Caixa", "1.1.2": "Bancos conta movimento", "1.1.3": "Clientes (duplicatas a receber)", "2.1.1": "Fornecedores", "3.1.1": "Receita de serviços", "4.1.1": "Despesa com material de escritório", "4.1.2": "Despesa com aluguel"}}
{"evento": "chamada", "iteracao": 2, "ferramenta": "registrar_lancamento", "entrada": {"debito": "1.1.1", "credito": "4.1.2", "valor_centavos": 250000, "historico": "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.", "justificativa": "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária."}}
{"evento": "retorno", "ferramenta": "registrar_lancamento", "status": "error", "saida": {"erro": "debito incompatível com a operação. Use 4.1.2 (Despesa com aluguel). credito incompatível com a operação. Use 1.1.2 (Bancos conta movimento)"}}
{"evento": "chamada", "iteracao": 3, "ferramenta": "registrar_lancamento", "entrada": {"debito": "4.1.2", "credito": "1.1.2", "valor_centavos": 250000, "historico": "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.", "justificativa": "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária."}}
{"evento": "retorno", "ferramenta": "registrar_lancamento", "status": "success", "saida": {"partidas": [{"natureza": "debito", "conta": "4.1.2", "valor_centavos": 250000, "nome": "Despesa com aluguel"}, {"natureza": "credito", "conta": "1.1.2", "valor_centavos": 250000, "nome": "Bancos conta movimento"}], "valor_reais": "2500", "historico": "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.", "justificativa": "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.", "totais_centavos": {"debito": 250000, "credito": 250000}}}
{"evento": "lancamento_final", "partidas": [{"natureza": "debito", "conta": "4.1.2", "valor_centavos": 250000, "nome": "Despesa com aluguel"}, {"natureza": "credito", "conta": "1.1.2", "valor_centavos": 250000, "nome": "Bancos conta movimento"}], "valor_reais": "2500", "historico": "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.", "justificativa": "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.", "totais_centavos": {"debito": 250000, "credito": 250000}}
~~~

## 7. Autoavaliação
O agente concluiu a operação A sem dicas na entrada. Na segunda iteração o modelo propôs debitar Caixa e creditar a despesa. O validador local identificou a despesa pelo nome no catálogo e o meio de pagamento pela descrição, rejeitou a tentativa e indicou ambos os códigos ao modelo. Na terceira iteração o modelo corrigiu as partidas. A justificativa ainda repete a descrição. As operações opcionais B e C ficaram fora desta avaliação. O lançamento fica em memória e no log, sem integração com um livro contábil externo. A validação semântica depende de termos reconhecidos e pode ser parcial em descrições diferentes das estudadas. Uma próxima melhoria seria testar a escolha das contas e a conversão de valores em vários cenários, inclusive com descrições ambíguas.
