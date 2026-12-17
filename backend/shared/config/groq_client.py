from groq import Groq
from shared.config.settings import settings

_groq_client: Groq | None = None


def get_groq_client() -> Groq:
    global _groq_client
    if _groq_client is None:
        _groq_client = Groq(api_key=settings.groq_api_key)
    return _groq_client


def create_chat_completion(
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.7,
    top_p: float = 0.8,
    max_tokens: int = 2048,
    reasoning_effort: str = "low",
) -> str:
    client = get_groq_client()
    response = client.chat.completions.create(
        model=settings.groq_model,
        messages=messages, # type: ignore[arg-type]
        temperature=temperature,
        top_p=top_p,
        max_tokens=max_tokens,
        reasoning_effort=reasoning_effort, # type: ignore[arg-type]
        reasoning_format="hidden",
    )
    return response.choices[0].message.content or ""