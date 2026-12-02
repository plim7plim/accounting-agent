import argparse
from functools import partial

from accounting_agent.agents.classifier import classify
from accounting_agent.config import get_settings
from accounting_agent.llm.client import LLMError, generate


def main() -> None:
    parser = argparse.ArgumentParser(description="Classifica um lançamento fictício.")
    parser.add_argument("descricao", help="Descrição do lançamento entre aspas.")
    parser.add_argument(
        "--lancamento", action="store_true", help="Executa o fluxo de partidas dobradas."
    )
    args = parser.parse_args()

    if args.lancamento:
        from accounting_agent.llm.posting import run_posting

        try:
            run_posting(args.descricao, get_settings())
        except LLMError as exc:
            parser.exit(1, f"Erro: {exc}\n")
        except ValueError as exc:
            parser.exit(1, f"Erro: {exc}\n")
        return

    try:
        category = classify(args.descricao, partial(generate, get_settings()))
    except (LLMError, ValueError) as exc:
        parser.exit(1, f"Erro: {exc}\n")

    print(category.value)


if __name__ == "__main__":
    main()
