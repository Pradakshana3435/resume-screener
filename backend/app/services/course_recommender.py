# Curated skill -> course mapping.
# Keys should be lowercase for case-insensitive matching.

COURSE_LIBRARY = {
    "sql": [
        {"name": "SQL for Data Science (Coursera)", "url": "https://www.coursera.org/learn/sql-for-data-science", "type": "free-audit"},
        {"name": "SQL Tutorial (freeCodeCamp)", "url": "https://www.freecodecamp.org/news/learn-sql-tutorial/", "type": "free"}
    ],
    "postgresql": [
        {"name": "PostgreSQL Tutorial (freeCodeCamp)", "url": "https://www.freecodecamp.org/news/postgresql-tutorial/", "type": "free"}
    ],
    "sql server": [
        {"name": "SQL Server Tutorial (Microsoft Learn)", "url": "https://learn.microsoft.com/en-us/training/paths/get-started-sql-server/", "type": "free"}
    ],
    "power bi": [
        {"name": "Power BI Fundamentals (Microsoft Learn)", "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi", "type": "free"}
    ],
    "power query": [
        {"name": "Power Query Documentation (Microsoft Learn)", "url": "https://learn.microsoft.com/en-us/power-query/", "type": "free"}
    ],
    "tableau": [
        {"name": "Tableau Training (Official)", "url": "https://www.tableau.com/learn/training", "type": "free"}
    ],
    "python": [
        {"name": "Python for Everybody (Coursera)", "url": "https://www.coursera.org/specializations/python", "type": "free-audit"},
        {"name": "Python Tutorial (freeCodeCamp)", "url": "https://www.freecodecamp.org/news/python-full-course/", "type": "free"}
    ],
    "aws": [
        {"name": "AWS Cloud Practitioner Essentials", "url": "https://aws.amazon.com/training/digital/aws-cloud-practitioner-essentials/", "type": "free"}
    ],
    "azure": [
        {"name": "Azure Fundamentals (Microsoft Learn)", "url": "https://learn.microsoft.com/en-us/training/paths/azure-fundamentals/", "type": "free"}
    ],
    "machine learning": [
        {"name": "Machine Learning Specialization (Coursera/Andrew Ng)", "url": "https://www.coursera.org/specializations/machine-learning-introduction", "type": "free-audit"}
    ],
    "data modeling": [
        {"name": "Data Modeling Basics (Google/Coursera)", "url": "https://www.coursera.org/learn/foundations-data", "type": "free-audit"}
    ],
    "data manipulation": [
        {"name": "Data Wrangling with Pandas", "url": "https://www.freecodecamp.org/news/data-analysis-with-python-course/", "type": "free"}
    ],
    "excel": [
        {"name": "Excel Skills for Business (Coursera)", "url": "https://www.coursera.org/specializations/excel", "type": "free-audit"}
    ],
    "docker": [
        {"name": "Docker Tutorial (freeCodeCamp)", "url": "https://www.freecodecamp.org/news/docker-tutorial-for-beginners/", "type": "free"}
    ],
    "git": [
        {"name": "Git and GitHub for Beginners (freeCodeCamp)", "url": "https://www.freecodecamp.org/news/git-and-github-for-beginners/", "type": "free"}
    ],
}


def get_courses_for_skill(skill: str) -> list:
    """
    Look up curated course recommendations for a given skill.
    Returns an empty list if no match is found (handled gracefully upstream).
    """
    normalized_skill = skill.lower().strip()
    return COURSE_LIBRARY.get(normalized_skill, [])


def get_course_recommendations(missing_skills: list) -> dict:
    """
    Given a list of missing skills, return course recommendations for each.
    Skills not in our library are listed with an empty course list.
    """
    recommendations = {}
    for skill in missing_skills:
        recommendations[skill] = get_courses_for_skill(skill)
    return recommendations