from fastapi.testclient import TestClient

from app import db
from app.main import app


def test_profile_job_and_match_flow(tmp_path, monkeypatch):
    database = str(tmp_path / "test.db")
    monkeypatch.setattr(db, "DEFAULT_DB", database)
    with TestClient(app) as client:
        profile = {
            "full_name": "Test Candidate",
            "education": "Electrical and Electronics Engineering",
            "skills": ["Altium", "PCB"],
            "interests": ["UAV", "avionics"],
            "preferred_roles": ["Avionics Engineer"],
        }
        assert client.put("/profile", json=profile).status_code == 200
        created = client.post("/jobs", json={
            "company": "Example",
            "title": "Junior Avionics Engineer",
            "description": "UAV PCB design with Altium",
            "requirements": ["Altium"],
        })
        assert created.status_code == 201
        job_id = created.json()["id"]
        match = client.get(f"/jobs/{job_id}/match")
        assert match.status_code == 200
        assert match.json()["score"] > 0
        assert client.patch(f"/jobs/{job_id}/status", json={"status": "applied"}).json()["status"] == "applied"
