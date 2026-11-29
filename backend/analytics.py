import json
from collections import Counter

from backend import store


STAGES = ("submitted", "shortlisted", "interview", "offer", "rejected")
PENDING = {"queued", "running", "paused", "needs_answer", "review", "manual", "submitting"}


def summary():
    with store.connection() as db:
        db.execute("BEGIN")
        jobs = db.execute(
            """SELECT j.state, j.confirmation, j.analysis, j.document, j.cover_letter, j.error, o.stage
               FROM jobs j LEFT JOIN application_outcomes o ON o.job_id=j.id"""
        ).fetchall()
        usage = db.execute(
            "SELECT model, COUNT(*) AS requests, SUM(tokens) AS tokens FROM usage GROUP BY model ORDER BY model"
        ).fetchall()

    stages = Counter()
    groups = {key: Counter() for key in ("company", "title", "location", "skills", "errors")}
    totals = Counter({key: 0 for key in (
        "verified", "recorded", "pending", "preparation_failures", "uncertain", "resumes", "cover_letters",
    )})
    for job in jobs:
        verified = job["state"] == "applied" and bool(job["confirmation"])
        stage = job["stage"] or ("submitted" if verified else None)
        totals["verified"] += verified
        totals["pending"] += job["state"] in PENDING and stage is None
        totals["preparation_failures"] += job["state"] == "failed"
        totals["uncertain"] += job["state"] == "uncertain"
        totals["resumes"] += bool(job["document"])
        totals["cover_letters"] += bool(job["cover_letter"])
        if stage:
            totals["recorded"] += 1
            stages[stage] += 1
        if job["error"]:
            groups["errors"][job["error"]] += 1
        analysis = json.loads(job["analysis"]) if job["analysis"] else {}
        if stage:
            for key in ("company", "title", "location"):
                label = analysis.get(key, "").strip() or "Unspecified"
                groups[key][label] += 1
        skills = {" ".join(skill.casefold().split()) for skill in analysis.get("required_skills", [])}
        groups["skills"].update(skills - {""})

    responses = sum(stages[stage] for stage in STAGES[1:])
    return {
        "tracked": len(jobs), **totals, "responses": responses,
        "response_rate": round(100 * responses / totals["recorded"]) if totals["recorded"] else None,
        "stages": {stage: stages[stage] for stage in STAGES},
        "groups": {
            key: [{"label": label, "count": count} for label, count in
                  sorted(counter.items(), key=lambda row: (-row[1], row[0].casefold()))[:10]]
            for key, counter in groups.items()
        },
        "usage": [dict(row) for row in usage],
    }
