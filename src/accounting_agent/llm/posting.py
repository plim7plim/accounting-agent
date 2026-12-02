from langchain_openai import ChatOpenAI
from openai import OpenAIError

from accounting_agent.agents.posting import executar
from accounting_agent.config import Settings
from accounting_agent.llm.client import LLMError


def run_posting(descricao: str, settings: Settings) -> None:
    if not descricao.strip():
        raise ValueError("Informe a descrição da operação.")
    try:
        modelo = ChatOpenAI(
            model=settings.model,
            base_url=settings.base_url,
            api_key=settings.api_key or "local",
            timeout=30,
            max_retries=2,
        )
        executar(modelo, descricao)
    except (OpenAIError, RuntimeError) as exc:
        raise LLMError(str(exc)) from exc
