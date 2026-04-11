import os
from dotenv import load_dotenv


load_dotenv()


def get_env_var(name, default=None):
    return os.getenv(name, default)


def get_required_env_var(name):
    value = os.getenv(name)
    if not value:
        raise ValueError(
            f"Falta la variable de entorno requerida: {name}. "
            "Revisa tu archivo .env"
        )
    return value
