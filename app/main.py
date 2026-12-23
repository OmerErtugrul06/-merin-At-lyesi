"""FastAPI entry point for AeroCareer AI."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app import db
from app.scoring import score_job


class ProfileIn(BaseModel):
    full_name: str = ""
    education: str = ""
    skills: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)
    preferred_roles: list[str] = Field(default_factory=list)


class JobIn(BaseModel):
    company: str = Field(min_length=1, max_length=160)
    title: str = Field(min_length=1, max_length=200)
    location: str = ""
    source_url: str = ""
    description: str = ""
    requirements: list[str] = Field(default_factory=list)


class StatusIn(BaseModel):
    status: Literal["saved", "reviewing", "applied", "interview", "rejected", "offer", "withdrawn"]


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="AeroCareer AI",
    description="Local-first career intelligence for aerospace, UAV and avionics roles.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "app": "AeroCareer AI"}


@app.get("/profile")
def read_profile():
    return db.get_profile()


@app.put("/profile")
def write_profile(profile: ProfileIn):
    return db.save_profile(profile.model_dump())


@app.get("/jobs")
def read_jobs():
    return db.list_jobs()


@app.post("/jobs", status_code=201)
def create_job(job: JobIn):
    return db.add_job(job.model_dump())


@app.get("/jobs/{job_id}/match")
def match_job(job_id: int):
    job = db.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    profile = db.get_profile() or {}
    return {"job_id": job_id, **score_job(profile, job)}


@app.patch("/jobs/{job_id}/status")
def change_status(job_id: int, payload: StatusIn):
    if not db.update_job_status(job_id, payload.status):
        raise HTTPException(status_code=404, detail="Job not found")
    return {"job_id": job_id, "status": payload.status}


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(Path(__file__).parent / "static" / "index.html")
