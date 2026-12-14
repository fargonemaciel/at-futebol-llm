import os

from langchain_openai import ChatOpenAI


def criar_modelo():
    chave = os.getenv("GROQ_API_KEY")

    if not chave:
        raise ValueError("Configure a variável GROQ_API_KEY antes de executar.")

    return ChatOpenAI(
        model="openai/gpt-oss-20b",
        api_key=chave,
        base_url="https://api.groq.com/openai/v1",
        temperature=0,
        reasoning_effort="low",
        max_tokens=4096,
        use_responses_api=False,
        timeout=60,
        max_retries=2,
    )
