from importlib import import_module


def run_career_transition_crew(
    perfil_usuario: str,
    nuevo_puesto: str,
    modelo: str = "groq/llama-3.3-70b-versatile",
) -> str:
    crewai = import_module("crewai")

    Agent = crewai.Agent
    Task = crewai.Task
    Crew = crewai.Crew
    Process = crewai.Process
    LLM = getattr(crewai, "LLM", None)

    if LLM is None:
        raise RuntimeError(
            "La version instalada de CrewAI no expone LLM. "
            "Actualiza CrewAI o ajusta la configuracion del proveedor."
        )

    llm = LLM(model=modelo)

    perfilador = Agent(
        role="Perfilador de Talento",
        goal="Extraer habilidades, experiencia y senales transferibles del perfil.",
        backstory=(
            "Especialista en analisis curricular, identifica fortalezas y evidencia "
            "relevante para un cambio de rol."
        ),
        llm=llm,
        verbose=False,
    )

    analista_brechas = Agent(
        role="Analista de Brechas",
        goal="Detectar gaps entre perfil actual y requisitos del nuevo puesto.",
        backstory=(
            "Consultor de empleabilidad que traduce requisitos en capacidades "
            "concretas y medibles."
        ),
        llm=llm,
        verbose=False,
    )

    planificador = Agent(
        role="Planificador de Transicion",
        goal="Generar un plan de accion realista, priorizado y accionable.",
        backstory=(
            "Coach profesional orientado a resultados en 30-60-90 dias."
        ),
        llm=llm,
        verbose=False,
    )

    task_1 = Task(
        description=(
            "Analiza el perfil del usuario y extrae habilidades tecnicas, habilidades "
            "blandas, experiencia relevante, certificaciones, herramientas e idiomas.\n\n"
            f"PERFIL DEL USUARIO:\n{perfil_usuario}"
        ),
        expected_output=(
            "Lista estructurada de fortalezas y evidencias en formato markdown."
        ),
        agent=perfilador,
    )

    task_2 = Task(
        description=(
            "Con base en el analisis del perfil, compara contra el puesto objetivo y "
            "detecta brechas priorizadas.\n\n"
            f"PUESTO OBJETIVO:\n{nuevo_puesto}"
        ),
        expected_output=(
            "Lista de brechas priorizadas por impacto y urgencia, con criterio explicito."
        ),
        agent=analista_brechas,
    )

    task_3 = Task(
        description=(
            "A partir de fortalezas y brechas, construye un plan de transicion con "
            "acciones semanales, recursos sugeridos y metricas de progreso."
        ),
        expected_output=(
            "Roadmap claro en markdown con horizonte 30-60-90 dias."
        ),
        agent=planificador,
    )

    crew = Crew(
        agents=[perfilador, analista_brechas, planificador],
        tasks=[task_1, task_2, task_3],
        process=Process.sequential,
        verbose=False,
    )

    result = crew.kickoff()
    return str(result)
