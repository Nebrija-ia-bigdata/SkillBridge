from typing import Dict, Any, List


def estimate_role_fit_score(
    profile_features: Dict[str, Any],
    target_role_requirements: Dict[str, Any],
) -> Dict[str, Any]:
    """Calcula una puntuacion de ajuste con desglose por categorias."""
    required_skills = {
        skill.strip().lower()
        for skill in target_role_requirements.get("required_skills", [])
        if str(skill).strip()
    }
    profile_skills = {
        skill.strip().lower()
        for skill in profile_features.get("skills", [])
        if str(skill).strip()
    }

    matched_skills = sorted(required_skills.intersection(profile_skills))
    missing_skills = sorted(required_skills - profile_skills)

    skill_score = 0
    if required_skills:
        skill_score = int((len(matched_skills) / len(required_skills)) * 100)

    years_required = int(target_role_requirements.get("years_required", 0) or 0)
    years_profile = int(profile_features.get("years_experience", 0) or 0)
    experience_score = 100
    if years_required > 0:
        experience_score = int(min(years_profile / years_required, 1) * 100)

    certifications_required = {
        cert.strip().lower()
        for cert in target_role_requirements.get("certifications", [])
        if str(cert).strip()
    }
    certifications_profile = {
        cert.strip().lower()
        for cert in profile_features.get("certifications", [])
        if str(cert).strip()
    }
    cert_score = 100
    if certifications_required:
        cert_score = int(
            (len(certifications_required.intersection(certifications_profile))
            / len(certifications_required))
            * 100
        )

    final_score = int(skill_score * 0.6 + experience_score * 0.25 + cert_score * 0.15)

    return {
        "fit_score": final_score,
        "breakdown": {
            "skills": skill_score,
            "experience": experience_score,
            "certifications": cert_score,
        },
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "rationale": "Puntuacion heuristica basada en skills, experiencia y certificaciones.",
    }


def get_learning_resources(
    missing_skills: List[str],
    level: str = "intermediate",
    language: str = "es",
    budget: str = "free",
    weekly_hours: int = 6,
) -> Dict[str, Any]:
    """Genera recomendaciones de aprendizaje priorizadas segun brechas detectadas."""
    resources = []
    normalized_level = (level or "intermediate").lower()

    for i, skill in enumerate(missing_skills[:10], start=1):
        skill_text = str(skill).strip()
        if not skill_text:
            continue

        if budget == "free":
            provider = "Curso abierto"
            estimated_cost = "0 EUR"
        else:
            provider = "Plataforma profesional"
            estimated_cost = "20-60 EUR"

        hours = max(2, weekly_hours)
        if normalized_level == "beginner":
            duration_weeks = 6
        elif normalized_level == "advanced":
            duration_weeks = 3
        else:
            duration_weeks = 4

        resources.append(
            {
                "priority": i,
                "skill": skill_text,
                "resource_title": f"Ruta de aprendizaje: {skill_text}",
                "provider": provider,
                "language": language,
                "estimated_duration_weeks": duration_weeks,
                "estimated_weekly_hours": hours,
                "estimated_cost": estimated_cost,
            }
        )

    return {
        "plan_summary": "Recursos priorizados para cerrar brechas del puesto objetivo.",
        "resources": resources,
    }
