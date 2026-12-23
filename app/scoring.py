"""Transparent keyword-based matching for candidate profiles and vacancies."""

from __future__ import annotations

import re
from collections.abc import Iterable


def _normalise(value: str) -> str:
    return re.sub(r"[^a-z0-9çğıöşü]+", " ", value.casefold()).strip()


def _tokens(values: Iterable[str]) -> set[str]:
    return {token for value in values for token in _normalise(value).split() if len(token) > 1}


def score_job(profile: dict, job: dict) -> dict:
    """Return a 0-100 score with matched and missing skill keywords.

    This is a simple transparent baseline, not an AI hiring decision. It should
    support the candidate's review rather than make decisions on their behalf.
    """
    skills = _tokens(profile.get("skills", []))
    interests = _tokens(profile.get("interests", []))
    preferred_roles = _tokens(profile.get("preferred_roles", []))

    description = _normalise(" ".join([
        str(job.get("title", "")),
        str(job.get("company", "")),
        str(job.get("description", "")),
        " ".join(job.get("requirements", [])),
    ]))
    words = set(description.split())

    matched_skills = sorted(skills & words)
    matched_interests = sorted(interests & words)
    matched_roles = sorted(preferred_roles & words)

    # Skills carry the most weight; interests and role alignment add context.
    skill_ratio = len(matched_skills) / max(len(skills), 1)
    interest_ratio = len(matched_interests) / max(len(interests), 1)
    role_ratio = len(matched_roles) / max(len(preferred_roles), 1)
    score = round(100 * (0.65 * skill_ratio + 0.20 * interest_ratio + 0.15 * role_ratio))

    return {
        "score": min(score, 100),
        "matched_skills": matched_skills,
        "matched_interests": matched_interests,
        "matched_roles": matched_roles,
        "note": "Keyword-based estimate. Read the original vacancy and verify every requirement.",
    }
