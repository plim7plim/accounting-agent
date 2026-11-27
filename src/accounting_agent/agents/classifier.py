from collections.abc import Callable

from accounting_agent.skills.classification import INSTRUCTIONS
from accounting_agent.tools.categories import Category, normalize_category


def classify(description: str, generate: Callable[[str, str], str]) -> Category:
    description = description.strip()
    if not description:
        raise ValueError("Informe uma descrição de lançamento.")
    return normalize_category(generate(INSTRUCTIONS, description))
