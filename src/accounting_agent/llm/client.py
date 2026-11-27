import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from accounting_agent.config import Settings


class LLMError(RuntimeError):
    """Falha de comunicação ou resposta incompatível do provedor."""


def generate(settings: Settings, instructions: str, description: str) -> str:
    payload = {
        "model": settings.model,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": description},
        ],
    }
    headers = {"Content-Type": "application/json"}
    if settings.api_key:
        headers["Authorization"] = f"Bearer {settings.api_key}"
    request = Request(
        f"{settings.base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            content = json.load(response)["choices"][0]["message"]["content"]
    except HTTPError as exc:
        raise LLMError(f"O provedor retornou HTTP {exc.code}.") from exc
    except (URLError, TimeoutError) as exc:
        raise LLMError("Falha de conexão com o provedor do LLM.") from exc
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise LLMError("O provedor retornou uma resposta incompatível.") from exc

    if not isinstance(content, str) or not content.strip():
        raise LLMError("O provedor retornou uma resposta sem texto.")
    return content
