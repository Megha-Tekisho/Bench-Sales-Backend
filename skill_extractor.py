import spacy

nlp = spacy.load("en_core_web_sm")

# Known tech skills — matched against resume/JD text (case-insensitive)
SKILLS_DB = [
    "python",
    "java",
    "c++",
    "c#",
    "javascript",
    "typescript",
    "react",
    "angular",
    "vue",
    "nodejs",
    "node.js",
    "sql",
    "mysql",
    "postgresql",
    "postgres",
    "mongodb",
    "redis",
    "machine learning",
    "deep learning",
    "nlp",
    "artificial intelligence",
    "data science",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "html",
    "css",
    "django",
    "flask",
    "fastapi",
    "spring",
    "git",
    "github",
    "gitlab",
    "ci/cd",
    "jenkins",
    "linux",
    "tensorflow",
    "pytorch",
    "pandas",
    "numpy",
    "scikit-learn",
    "spark",
    "hadoop",
    "rest api",
    "graphql",
    "microservices",
    "agile",
    "scrum",
    "tableau",
    "power bi",
    "excel",
    "selenium",
    "jira",
]


def extract_skills(text):
    """
    Scan document text for known skills from SKILLS_DB.
    Uses substring matching so multi-word skills like 'machine learning' are found.
    """
    if not text:
        return []

    text_lower = text.lower()
    found_skills = set()

    # Longer skills first so 'machine learning' wins over 'learning'
    for skill in sorted(SKILLS_DB, key=len, reverse=True):
        if skill in text_lower:
            found_skills.add(skill)

    return sorted(found_skills)
