import os
from dotenv import load_dotenv


load_dotenv()


def get_env_var(name, default=None):
    """Obtiene una variable de entorno con valor por defecto opcional."""
    return os.getenv(name, default)


def get_required_env_var(name):
    """Obtiene una variable de entorno obligatoria o lanza error claro."""
    value = os.getenv(name)
    if not value:
        raise ValueError(
            f"Falta la variable de entorno requerida: {name}. "
            "Revisa tu archivo .env"
        )
    return value
