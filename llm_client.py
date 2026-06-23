import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI()

MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")


def ask_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Envía contexto al modelo generativo y devuelve una respuesta de texto.
    """

    response = client.responses.create(
        model=MODEL,
        input=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    )

    return response.output_text