import json
from importlib import import_module

from ..config import get_env_var, get_required_env_var
from .functions import estimate_role_fit_score, get_learning_resources
from .tools import TOOL_DEFINITIONS


FUNCTION_MAP = {
    "estimate_role_fit_score": estimate_role_fit_score,
    "get_learning_resources": get_learning_resources,
}


def _get_openai_client(base_url=None, api_key_env_var="OPENAI_API_KEY"):
    openai_module = import_module("openai")
    OpenAI = openai_module.OpenAI
    return OpenAI(
        api_key=get_required_env_var(api_key_env_var),
        base_url=base_url,
    )


def _is_quota_error(error: Exception) -> bool:
    error_text = str(error).lower()
    return "insufficient_quota" in error_text or "error code: 429" in error_text


def _run_with_client(client, user_prompt: str, model: str, max_iterations: int = 2) -> dict:
    messages = [
        {
            "role": "system",
            "content": (
                "Eres un asistente de orientacion laboral. "
                "Si aporta valor, usa las funciones disponibles para responder "
                "con resultados estructurados y accionables."
            ),
        },
        {"role": "user", "content": user_prompt},
    ]

    tool_traces = []

    for _ in range(max_iterations):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto",
        )

        message = response.choices[0].message
        messages.append(message)

        tool_calls = getattr(message, "tool_calls", None) or []
        if not tool_calls:
            return {
                "answer": message.content or "",
                "tool_traces": tool_traces,
            }

        for tool_call in tool_calls:
            function_name = tool_call.function.name
            raw_args = tool_call.function.arguments or "{}"
            parsed_args = json.loads(raw_args)

            if function_name not in FUNCTION_MAP:
                result = {
                    "error": f"Funcion no soportada: {function_name}",
                }
            else:
                result = FUNCTION_MAP[function_name](**parsed_args)

            tool_traces.append(
                {
                    "tool": function_name,
                    "arguments": parsed_args,
                    "result": result,
                }
            )

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": json.dumps(result, ensure_ascii=True),
                }
            )

    final_response = client.chat.completions.create(
        model=model,
        messages=messages,
    )

    return {
        "answer": final_response.choices[0].message.content or "",
        "tool_traces": tool_traces,
    }


def run_openai_function_calling(
    user_prompt: str,
    model: str = "gpt-4o-mini",
    max_iterations: int = 2,
) -> dict:
    try:
        client = _get_openai_client(api_key_env_var="OPENAI_API_KEY")
        result = _run_with_client(
            client=client,
            user_prompt=user_prompt,
            model=model,
            max_iterations=max_iterations,
        )
        result["provider"] = "openai"
        return result
    except Exception as e:
        groq_key_available = bool(get_env_var("GROQ_API_KEY"))
        if not (_is_quota_error(e) and groq_key_available):
            raise

    groq_model = "llama-3.3-70b-versatile"
    groq_client = _get_openai_client(
        base_url="https://api.groq.com/openai/v1",
        api_key_env_var="GROQ_API_KEY",
    )
    result = _run_with_client(
        client=groq_client,
        user_prompt=user_prompt,
        model=groq_model,
        max_iterations=max_iterations,
    )
    result["provider"] = "groq"
    return result
