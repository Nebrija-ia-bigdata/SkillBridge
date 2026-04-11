from groq import Groq
from .config import get_required_env_var

_cliente = None


def get_groq_client():
    global _cliente
    if _cliente is None:
        _cliente = Groq(api_key=get_required_env_var("GROQ_API_KEY"))
    return _cliente


def create_chat_completion(messages, modelo, max_tokens=1024):
    client = get_groq_client()
    return client.chat.completions.create(
        model=modelo,
        messages=messages,
        max_tokens=max_tokens,
    )


def summarize_text(texto, modelo="llama-3.3-70b-versatile"):
    completion = create_chat_completion(
        messages=[
            {
                "role": "user",
                "content": f"Resume este texto de forma clara y breve:\n\n{texto}",
            }
        ],
        modelo=modelo,
        max_tokens=1024,
    )
    return completion.choices[0].message.content


def ask_about_text(contexto, pregunta, modelo="llama-3.1-8b-instant"):
    completion = create_chat_completion(
        messages=[
            {
                "role": "user",
                "content": f"Contexto: {contexto}\n\nPregunta: {pregunta}",
            }
        ],
        modelo=modelo,
        max_tokens=1024,
    )
    return completion.choices[0].message.content
