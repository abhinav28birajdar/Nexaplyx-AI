from backend import matching


def preparation(analysis, candidate):
    facts = candidate["facts"]
    coverage = matching.skill_coverage(analysis["required_skills"], facts)
    skills = coverage["skills"] if coverage else []
    gaps = [row["skill"] for row in skills if row["evidence"] is None]
    fact_ids = list(dict.fromkeys(
        index for index in analysis.get("relevant_fact_ids", []) if 0 <= index < len(facts)
    ))
    evidence = list(dict.fromkeys(facts[index] for index in fact_ids))[:4]

    return {
        "company": analysis["company"],
        "title": analysis["title"],
        "posting_summary": analysis["summary"],
        "sections": [
            {"title": "Company and role", "prompts": [
                f"Why are you interested in the {analysis['title']} role at {analysis['company']}?",
                "Which responsibility in the posting would you prioritize in your first month, and what would you ask the team about it?",
                "What would you ask the interviewer about the team's current work and how success is measured?",
            ]},
            {"title": "Technical practice", "prompts": [
                f"How would you use {row['skill']} for a task in the posting? Explain a trade-off and how you would test your approach."
                for row in skills[:8]
            ]},
            {"title": "Experience and projects", "prompts": [
                f'Your resume says “{fact}”. What was the goal, what did you personally do, and how did you evaluate the result?'
                for fact in evidence
            ]},
            {"title": "Behavioral practice", "prompts": [
                "Describe a disagreement about how to approach a task. How did you resolve it and what did you learn?",
                "Tell me about a mistake you caught late. What did you change after it happened?",
                "Which of your previous responsibilities would help you contribute in this role?",
            ]},
        ],
        "skills_to_review": gaps,
        "qualifications_to_review": [
            *analysis.get("required_qualifications", []), *analysis.get("preferred_qualifications", []),
        ],
        "checklist": [
            "Review the employer's posting and confirm the interview format.",
            "Rehearse a concise introduction and two examples from your resume.",
            "Practice technical questions and review any skill gaps.",
            "Prepare questions for the interviewer.",
        ],
    }
