TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "estimate_role_fit_score",
            "description": "Calcula un score de ajuste entre perfil y requisitos de un puesto.",
            "parameters": {
                "type": "object",
                "properties": {
                    "profile_features": {
                        "type": "object",
                        "description": "Datos del perfil: skills, experiencia y certificaciones.",
                    },
                    "target_role_requirements": {
                        "type": "object",
                        "description": "Requisitos del puesto objetivo.",
                    },
                },
                "required": ["profile_features", "target_role_requirements"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_learning_resources",
            "description": "Devuelve recursos de aprendizaje priorizados para skills faltantes.",
            "parameters": {
                "type": "object",
                "properties": {
                    "missing_skills": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "level": {
                        "type": "string",
                        "enum": ["beginner", "intermediate", "advanced"],
                    },
                    "language": {"type": "string"},
                    "budget": {
                        "type": "string",
                        "enum": ["free", "paid"],
                    },
                    "weekly_hours": {"type": "integer"},
                },
                "required": ["missing_skills"],
            },
        },
    },
]
