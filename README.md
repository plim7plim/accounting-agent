# Accounting Agent

Protótipo educacional para o curso do I2A2 Brasil. A partir da descrição de um lançamento fictício, o agente consulta um LLM e imprime uma categoria: `RECEITA`, `DESPESA` ou `REVISAR`. As categorias simplificam o exercício. Use apenas dados sintéticos.

## Instalação

Na pasta do projeto, com Python 3.11 ou superior, crie um ambiente virtual e instale o pacote. No PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

No Linux ou macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
cp .env.example .env
```

## Execução

No `.env`, preencha `LLM_MODEL` com o identificador de um modelo disponível no seu provedor e `LLM_API_KEY` quando o endpoint exigir autenticação. `LLM_BASE_URL` aponta para a API da OpenAI no exemplo e pode ser ajustado para outro servidor compatível com Chat Completions. O Git ignora o `.env`.

```powershell
.\.venv\Scripts\python.exe -m accounting_agent "Venda de mercadorias por R$ 1.200"
```

No Linux ou macOS, use `.venv/bin/python` no lugar de `.\.venv\Scripts\python.exe`. A saída esperada para esse exemplo é `RECEITA`. Use `--help` para consultar a interface.

## Desafio do Ciclo 1 · AccountingAgent 0.4

Use um modelo compatível com saída estruturada e chamadas de ferramentas. O modo
`--lancamento` gera um plano, consulta as contas, executa o lançamento em partidas
dobradas e registra as etapas como JSONL.

```powershell
.\.venv\Scripts\python.exe -m accounting_agent --lancamento 'Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.' | Tee-Object evidencias-operacao-a.jsonl
```

O lançamento esperado tem débito em 4.1.2 e crédito em 1.1.2. Consulte o
[relatório do plano](docs/relatorio-ciclo-1.md) para conferir os requisitos de entrega.

A ferramenta de registro exige `valor_centavos` como inteiro positivo: R$ 2.500,00
correspondem a `250000`. Valores fracionários, booleanos e números enviados como texto
são rejeitados, sem conversão automática. O agente recebe o erro para corrigir a chamada.

## Testes

Os testes automatizados usam respostas simuladas e podem rodar sem chave ou acesso ao provedor.

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```

## Estrutura

- `src/accounting_agent/config.py` carrega as configurações do ambiente.
- `llm/` envia a requisição ao provedor.
- `agents/` coordena a classificação do lançamento.
- `tools/` valida a categoria retornada.
- `skills/` contém as instruções de classificação enviadas ao modelo.
- `tests/` cobre configuração, classificação e integração da CLI com um provedor simulado.
- [Experimentos com o LLM](docs/experimentos.md) registra casos, resultados e o roteiro de execução real.

Projeto baseado no [template do I2A2 Brasil](https://github.com/LucasZeD/i2a2-repo-template) e distribuído sob a [licença MIT](LICENSE).

### Validação da operação

A consulta ao catálogo precede o registro. O agente oferece ao modelo a ferramenta
da etapa atual e exige suporte a `tool_choice="required"`. A validação local compara
o valor em formato brasileiro e as contas com os indícios reconhecidos na descrição.
Para pagamentos simples, procura a despesa no catálogo e distingue transferência
bancária de dinheiro em espécie. Para recebimentos de duplicatas, verifica a baixa
de clientes. Se houver incompatibilidade, informa a correção ao modelo sem gravar
a tentativa. O limite total é de seis iterações.

As regras cobrem o vocabulário dos exemplos do curso. Quando a descrição não é
reconhecida, as verificações semânticas podem ser parciais. Use dados fictícios.
Veja a [execução real da operação A](docs/evidencias-operacao-a.jsonl).
