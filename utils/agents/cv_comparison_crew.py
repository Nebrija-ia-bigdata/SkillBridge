from importlib import import_module


def run_cv_comparison_crew(
    cv1_texto: str,
    cv2_texto: str,
    puesto_objetivo: str,
    modelo: str = "groq/llama-3.3-70b-versatile",
) -> str:
    """Ejecuta un flujo secuencial de CrewAI para comparativa A/B de CVs."""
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

    evaluador_a = Agent(
        role="Evaluador CV A",
        goal="Analizar el CV A frente al puesto objetivo.",
        backstory="Reclutador tecnico especializado en adecuacion de perfiles.",
        llm=llm,
        verbose=False,
    )

    evaluador_b = Agent(
        role="Evaluador CV B",
        goal="Analizar el CV B frente al puesto objetivo.",
        backstory="Reclutador tecnico especializado en adecuacion de perfiles.",
        llm=llm,
        verbose=False,
    )

    arbitro_editor = Agent(
        role="Arbitro y Editor de CV",
        goal=(
            "Comparar resultados A/B, seleccionar ganador y proponer mejoras "
            "accionables para la version menos adecuada."
        ),
        backstory=(
            "Especialista ATS y consultor de marca profesional con enfoque en "
            "decisiones objetivas."
        ),
        llm=llm,
        verbose=False,
    )

    task_a = Task(
        description=(
            "Evalua el CV A para el puesto objetivo e identifica fortalezas, brechas y "
            "riesgos de descarte ATS.\n\n"
            f"PUESTO OBJETIVO:\n{puesto_objetivo}\n\n"
            f"CV A:\n{cv1_texto}"
        ),
        expected_output=(
            "Analisis estructurado del CV A con fortalezas y gaps en markdown."
        ),
        agent=evaluador_a,
    )

    task_b = Task(
        description=(
            "Evalua el CV B para el puesto objetivo e identifica fortalezas, brechas y "
            "riesgos de descarte ATS.\n\n"
            f"PUESTO OBJETIVO:\n{puesto_objetivo}\n\n"
            f"CV B:\n{cv2_texto}"
        ),
        expected_output=(
            "Analisis estructurado del CV B con fortalezas y gaps en markdown."
        ),
        agent=evaluador_b,
    )

    task_final = Task(
        description=(
            "Compara los resultados de CV A y CV B, determina un ganador para el puesto "
            "objetivo con criterios explicitos y propone mejoras concretas para el CV "
            "menos adecuado."
        ),
        expected_output=(
            "Decision final con ganador, razones, score comparativo y plan de mejora."
        ),
        agent=arbitro_editor,
    )

    crew = Crew(
        agents=[evaluador_a, evaluador_b, arbitro_editor],
        tasks=[task_a, task_b, task_final],
        process=Process.sequential,
        verbose=False,
    )

    result = crew.kickoff()
    return str(result)
