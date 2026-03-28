"""
Dashboard web server.

Run: uvicorn server:app --reload --port 8080
Open: http://localhost:8080
"""

import asyncio
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, BackgroundTasks, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from pydantic import BaseModel

import db
from config import settings
from models.company import CompanyStatus

app = FastAPI(title="Lead Pipeline Dashboard")
templates = Jinja2Templates(directory="templates_web")

# In-memory log for running pipeline jobs
job_logs: dict[str, list[str]] = {}
job_status: dict[str, str] = {}  # "running" | "done" | "error"


# ── HTML ──────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


# ── API: Stats ────────────────────────────────────────────────────────────────

@app.get("/api/stats")
def get_stats():
    counts = {}
    for status in CompanyStatus:
        companies = db.get_companies_by_status(status, limit=10000)
        counts[status.value] = len(companies)
    return counts


# ── API: Companies ────────────────────────────────────────────────────────────

@app.get("/api/industries")
def get_industries():
    return db.get_all_industries()


@app.get("/api/companies")
def get_companies():
    rows = []
    for status in CompanyStatus:
        for company in db.get_companies_by_status(status, limit=10000):
            evaluation = db.get_evaluation(company.id)
            site = db.get_generated_site(company.id)
            rows.append({
                "id": company.id,
                "slug": company.slug,
                "name": company.name,
                "website_url": company.website_url,
                "status": company.status,
                "industry": company.industry,
                "city": company.city,
                "employees": company.employees,
                "lighthouse_combined": evaluation.lighthouse_combined if evaluation else None,
                "visual_score": evaluation.visual_score if evaluation else None,
                "vercel_url": site.vercel_url if site else None,
            })
    # Sort by status order
    order = [s.value for s in CompanyStatus]
    rows.sort(key=lambda r: order.index(r["status"]) if r["status"] in order else 99)
    return rows


@app.get("/api/companies/{company_id}")
def get_company_detail(company_id: int):
    company = db.get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    evaluation = db.get_evaluation(company_id)
    content = db.get_content(company_id)
    site = db.get_generated_site(company_id)

    return {
        "company": {
            "id": company.id,
            "slug": company.slug,
            "name": company.name,
            "website_url": company.website_url,
            "status": company.status,
            "industry": company.industry,
            "city": company.city,
            "address": company.address,
            "employees": company.employees,
            "contact_email": company.contact_email,
            "contact_first_name": company.contact_first_name,
            "contact_last_name": company.contact_last_name,
            "contact_job_title": company.contact_job_title,
            "company_linkedin_url": company.company_linkedin_url,
            "source": company.source,
        },
        "evaluation": {
            "lighthouse_performance": evaluation.lighthouse_performance,
            "lighthouse_accessibility": evaluation.lighthouse_accessibility,
            "lighthouse_seo": evaluation.lighthouse_seo,
            "lighthouse_best_practices": evaluation.lighthouse_best_practices,
            "lighthouse_combined": evaluation.lighthouse_combined,
            "visual_score": evaluation.visual_score,
            "visual_issues": evaluation.visual_issues,
            "mobile_responsive": evaluation.mobile_responsive,
            "is_bad": evaluation.is_bad,
        } if evaluation else None,
        "content": {
            "tagline": content.tagline,
            "description": content.description,
            "services": [{"name": s.name, "description": s.description} for s in content.services],
            "phone": content.phone,
            "email": content.email,
        } if content else None,
        "site": {
            "template_used": site.template_used,
            "vercel_url": site.vercel_url,
            "output_path": site.output_path,
        } if site else None,
    }


# ── API: CSV Import ──────────────────────────────────────────────────────────

IMPORTS_DIR = settings.DATA_DIR / "imports"


def _run_csv_import(job_id: str, csv_path: str):
    """Run CSV import in a background thread."""
    job_status[job_id] = "running"
    job_logs[job_id] = []
    try:
        result = subprocess.run(
            [sys.executable, "main.py", "import", csv_path],
            capture_output=True,
            text=True,
            cwd=str(settings.BASE_DIR),
        )
        logs = (result.stdout + result.stderr).strip().split("\n")
        job_logs[job_id] = [l for l in logs if l]
        job_status[job_id] = "done" if result.returncode == 0 else "error"
    except Exception as e:
        job_logs[job_id] = [str(e)]
        job_status[job_id] = "error"


@app.post("/api/import-csv")
async def import_csv_endpoint(file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    IMPORTS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved_path = IMPORTS_DIR / f"{timestamp}_{file.filename}"
    with open(saved_path, "wb") as f:
        content = await file.read()
        f.write(content)

    job_id = f"import-{timestamp}"
    background_tasks.add_task(_run_csv_import, job_id, str(saved_path))
    return {"job_id": job_id, "status": "started", "file": file.filename}


# ── API: Pipeline actions ─────────────────────────────────────────────────────

def _run_step(job_id: str, step: str, company_id: int):
    """Run a pipeline step in a background thread and capture logs."""
    job_status[job_id] = "running"
    job_logs[job_id] = []

    try:
        result = subprocess.run(
            [sys.executable, "main.py", step, "--company-id", str(company_id)],
            capture_output=True,
            text=True,
            cwd=str(settings.BASE_DIR),
        )
        logs = (result.stdout + result.stderr).strip().split("\n")
        job_logs[job_id] = [l for l in logs if l]
        job_status[job_id] = "done" if result.returncode == 0 else "error"
    except Exception as e:
        job_logs[job_id] = [str(e)]
        job_status[job_id] = "error"


@app.post("/api/pipeline/{step}/{company_id}")
async def run_pipeline_step(step: str, company_id: int, background_tasks: BackgroundTasks):
    valid_steps = {"evaluate", "scrape", "generate", "build", "deploy"}
    if step not in valid_steps:
        raise HTTPException(status_code=400, detail=f"Unknown step: {step}")

    job_id = f"{step}-{company_id}"
    background_tasks.add_task(_run_step, job_id, step, company_id)
    return {"job_id": job_id, "status": "started"}


def _run_full_pipeline(job_id: str):
    job_status[job_id] = "running"
    job_logs[job_id] = []
    try:
        result = subprocess.run(
            [sys.executable, "main.py", "run"],
            capture_output=True,
            text=True,
            cwd=str(settings.BASE_DIR),
        )
        logs = (result.stdout + result.stderr).strip().split("\n")
        job_logs[job_id] = [l for l in logs if l]
        job_status[job_id] = "done" if result.returncode == 0 else "error"
    except Exception as e:
        job_logs[job_id] = [str(e)]
        job_status[job_id] = "error"


@app.post("/api/pipeline/run")
async def run_full_pipeline(background_tasks: BackgroundTasks):
    job_id = "full-pipeline"
    background_tasks.add_task(_run_full_pipeline, job_id)
    return {"job_id": job_id, "status": "started"}


@app.delete("/api/companies/{company_id}")
def delete_company(company_id: int):
    company = db.get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    db.delete_company(company_id)
    return {"deleted": company_id}


@app.get("/api/jobs/{job_id}")
def get_job_status(job_id: str):
    return {
        "job_id": job_id,
        "status": job_status.get(job_id, "not_found"),
        "logs": job_logs.get(job_id, []),
    }


# ── API: CSV export ────────────────────────────────────────────────────────────

@app.get("/api/export-csv")
def export_csv():
    """Generate and download a CSV of all deployed companies with their new websites."""
    from pipeline.outreach import export_sendr_csv
    csv_path = export_sendr_csv(limit=10000, all_deployed=True)
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="No deployed companies to export")
    return FileResponse(
        path=str(csv_path),
        media_type="text/csv",
        filename="leads.csv",
    )
