from __future__ import annotations

import re
from collections import Counter

from .models import Evidence, JobAnalysis, Selection


def _tokens(value: str) -> set[str]:
    return {x for x in re.findall(r"[a-z0-9+#.\-]{2,}", value.lower()) if x not in {"and", "the", "with", "for", "from"}}


def rank_evidence(items: list[Evidence], job: JobAnalysis) -> list[Selection]:
    job_tokens = _tokens(" ".join([*job.required_skills, *job.preferred_skills, *job.responsibilities, *job.domains, *job.keywords]))
    ranked: list[Selection] = []
    for i, item in enumerate(items):
        text = " ".join([item.company, item.title, item.project, *item.bullets, *item.skills, *item.domains])
        counts = Counter(_tokens(text))
        overlap = sum(min(2, counts[t]) for t in job_tokens if t in counts)
        exact_skills = len(_tokens(" ".join(item.skills)) & set(map(str.lower, job.required_skills)))
        score = overlap + exact_skills * 3
        bullets = []
        for j, bullet in enumerate(item.bullets):
            bscore = len(_tokens(bullet) & job_tokens)
            if bscore:
                bullets.append((bscore, j))
        bullets = [j for _, j in sorted(bullets, reverse=True)[:6]]
        ranked.append(Selection(evidence_index=i, selected_bullets=bullets, score=score, reason=f"{overlap} keyword overlaps; {exact_skills} exact required-skill matches"))
    return sorted(ranked, key=lambda x: x.score, reverse=True)
