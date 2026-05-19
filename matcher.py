def normalize_skills(skills):
    """Normalize skill strings for comparison."""
    return [s.strip().lower() for s in skills if s and s.strip()]


def calculate_match(resume_skills, jd_skills):
    """
    Compare resume skills against job description skills.

    Match % = (skills in both resume AND jd) / (total jd skills) × 100
    Example: 10 matched out of 13 required → 76.9% match
    """
    resume_set = set(normalize_skills(resume_skills))
    jd_set = set(normalize_skills(jd_skills))

    matched = resume_set & jd_set
    missing = jd_set - resume_set
    extra = resume_set - jd_set

    if len(jd_set) == 0:
        match_percentage = 0.0
    else:
        match_percentage = round((len(matched) / len(jd_set)) * 100, 2)

    return {
        "match_percentage": match_percentage,
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "extra_skills": sorted(extra),
        "total_jd_skills": len(jd_set),
        "total_resume_skills": len(resume_set),
    }
