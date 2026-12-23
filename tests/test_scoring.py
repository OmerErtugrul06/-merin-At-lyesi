from app.scoring import score_job


def test_score_explains_skill_matches():
    profile = {
        "skills": ["Altium", "MATLAB", "PCB"],
        "interests": ["UAV", "avionics"],
        "preferred_roles": ["Avionics Engineer"],
    }
    job = {
        "title": "Junior Avionics Engineer",
        "company": "Example Aerospace",
        "description": "UAV electronics and PCB design using Altium.",
        "requirements": ["Altium"],
    }
    result = score_job(profile, job)
    assert result["score"] > 0
    assert "altium" in result["matched_skills"]
    assert result["note"].startswith("Keyword-based")


def test_empty_profile_scores_zero():
    result = score_job({}, {"title": "Engineer", "description": "Aerospace"})
    assert result["score"] == 0
