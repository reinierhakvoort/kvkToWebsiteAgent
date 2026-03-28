"""
Sendr outreach CSV export.

Generates a CSV of deployed companies ready to import into Sendr.
"""

import csv
from pathlib import Path

import db
from config import settings
from models.company import CompanyStatus


SENDR_FIELDS = [
    "email",
    "first_name",
    "last_name",
    "job_title",
    "company_name",
    "old_website",
    "new_website_url",
    "industry",
    "city",
    "lighthouse_score",
    "top_issue",
]


def build_outreach_row(company_id: int):  # -> Optional[dict]
    company = db.get_company(company_id)
    if not company:
        return None

    site = db.get_generated_site(company_id)
    if not site or not site.vercel_url:
        return None

    evaluation = db.get_evaluation(company_id)
    lighthouse_score = ""
    top_issue = ""
    if evaluation:
        if evaluation.lighthouse_combined is not None:
            lighthouse_score = f"{evaluation.lighthouse_combined:.0f}/100"
        if evaluation.visual_issues:
            top_issue = evaluation.visual_issues[0]

    return {
        "email": company.contact_email or "",
        "first_name": company.contact_first_name or "",
        "last_name": company.contact_last_name or "",
        "job_title": company.contact_job_title or "",
        "company_name": company.name,
        "old_website": company.website_url,
        "new_website_url": site.vercel_url,
        "industry": company.industry or "",
        "city": company.city or "",
        "lighthouse_score": lighthouse_score,
        "top_issue": top_issue,
    }


def export_sendr_csv(limit: int = 100, all_deployed: bool = False) -> Path:
    if all_deployed:
        companies = db.get_companies_by_status(CompanyStatus.DEPLOYED, limit=limit)
        company_ids = [c.id for c in companies]
    else:
        company_ids = db.get_unexported_company_ids(limit=limit)

    if not company_ids:
        print("[outreach] No deployed companies to export")
        return settings.OUTREACH_CSV_PATH

    rows = []
    for company_id in company_ids:
        row = build_outreach_row(company_id)
        if row:
            rows.append(row)

    if not rows:
        print("[outreach] No valid rows to export")
        return settings.OUTREACH_CSV_PATH

    settings.OUTREACH_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

    # When exporting all, always overwrite; otherwise append
    if all_deployed:
        mode = "w"
    else:
        mode = "a" if settings.OUTREACH_CSV_PATH.exists() else "w"

    with open(settings.OUTREACH_CSV_PATH, mode, newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SENDR_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    # Mark as exported
    for company_id in company_ids:
        db.log_outreach_export(company_id)

    print(f"[outreach] Exported {len(rows)} companies to {settings.OUTREACH_CSV_PATH}")
    return settings.OUTREACH_CSV_PATH


def run_outreach(limit: int = 100) -> None:
    path = export_sendr_csv(limit=limit)
    print(f"[outreach] CSV saved to: {path}")
