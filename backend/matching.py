import re


def skill_coverage(required_skills, facts):
    """Measure explicit mentions in verified facts for candidate review."""
    normalized_facts = [" ".join(fact.casefold().split()) for fact in facts]
    rows = []
    seen = set()
    for skill in required_skills:
        label = " ".join(skill.split())
        key = label.casefold()
        if not key or key in seen or len(key) > 150:
            continue
        seen.add(key)
        pattern = re.compile(r"(?<![\w+#])" + re.escape(key) + r"(?![\w+#])")
        evidence = next((facts[i] for i, fact in enumerate(normalized_facts) if pattern.search(fact)), None)
        rows.append({"skill": label, "evidence": evidence})
    if not rows:
        return None
    covered = sum(row["evidence"] is not None for row in rows)
    return {"covered": covered, "total": len(rows), "percent": round(100 * covered / len(rows)), "skills": rows}
