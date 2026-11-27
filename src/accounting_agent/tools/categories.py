from enum import StrEnum


class Category(StrEnum):
    RECEITA = "RECEITA"
    DESPESA = "DESPESA"
    REVISAR = "REVISAR"


def normalize_category(response: str) -> Category:
    try:
        return Category(response.strip().upper())
    except ValueError:
        return Category.REVISAR
