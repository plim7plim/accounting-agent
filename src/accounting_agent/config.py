import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    base_url: str
    model: str
    api_key: str = field(repr=False)


def get_settings() -> Settings:
    load_dotenv(".env")
    model = os.getenv("LLM_MODEL", "").strip()
    if not model:
        raise ValueError("Defina LLM_MODEL no arquivo .env ou no ambiente.")

    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")
    if not base_url.startswith(("https://", "http://")):
        raise ValueError("LLM_BASE_URL deve começar com https:// ou http://.")
    api_key = os.getenv("LLM_API_KEY", "").strip()
    if base_url == "https://api.openai.com/v1" and not api_key:
        raise ValueError("Defina LLM_API_KEY para usar o endpoint da OpenAI.")
    return Settings(base_url, model, api_key)
