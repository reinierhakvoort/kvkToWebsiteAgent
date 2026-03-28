import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from config import settings
from models.company import Company, CompanyStatus
from models.content import ExtractedContent, GeneratedSite
from models.evaluation import WebsiteEvaluation

DB_PATH = settings.DB_PATH


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                website_url TEXT NOT NULL,
                address TEXT,
                city TEXT,
                industry TEXT,
                contact_email TEXT,
                contact_first_name TEXT,
                contact_last_name TEXT,
                contact_job_title TEXT,
                company_linkedin_url TEXT,
                source TEXT,
                employees INTEGER,
                status TEXT NOT NULL DEFAULT 'discovered',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                lighthouse_performance REAL,
                lighthouse_accessibility REAL,
                lighthouse_seo REAL,
                lighthouse_best_practices REAL,
                lighthouse_combined REAL,
                visual_score REAL,
                visual_issues TEXT,
                mobile_responsive INTEGER,
                is_bad INTEGER NOT NULL DEFAULT 0,
                evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (company_id) REFERENCES companies(id)
            );

            CREATE TABLE IF NOT EXISTS scraped_content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER UNIQUE NOT NULL,
                content_json TEXT NOT NULL,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (company_id) REFERENCES companies(id)
            );

            CREATE TABLE IF NOT EXISTS generated_sites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER UNIQUE NOT NULL,
                template_used TEXT NOT NULL,
                output_path TEXT NOT NULL,
                vercel_url TEXT,
                vercel_deployment_id TEXT,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (company_id) REFERENCES companies(id)
            );

            CREATE TABLE IF NOT EXISTS outreach_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER UNIQUE NOT NULL,
                csv_exported_at TIMESTAMP,
                email_sent_at TIMESTAMP,
                FOREIGN KEY (company_id) REFERENCES companies(id)
            );
        """)


# --- Company CRUD ---

def upsert_company(company: Company) -> int:
    with _get_conn() as conn:
        cur = conn.execute("""
            INSERT INTO companies (slug, name, website_url, address, city, industry,
                                   contact_email, contact_first_name, contact_last_name,
                                   contact_job_title, company_linkedin_url, source,
                                   employees, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slug) DO UPDATE SET
                name=excluded.name,
                website_url=excluded.website_url,
                address=excluded.address,
                city=excluded.city,
                industry=excluded.industry,
                contact_email=excluded.contact_email,
                contact_first_name=excluded.contact_first_name,
                contact_last_name=excluded.contact_last_name,
                contact_job_title=excluded.contact_job_title,
                company_linkedin_url=excluded.company_linkedin_url,
                source=excluded.source,
                employees=excluded.employees,
                updated_at=CURRENT_TIMESTAMP
            RETURNING id
        """, (
            company.slug, company.name, company.website_url,
            company.address, company.city, company.industry,
            company.contact_email, company.contact_first_name, company.contact_last_name,
            company.contact_job_title, company.company_linkedin_url, company.source,
            company.employees, company.status,
        ))
        row = cur.fetchone()
        return row["id"]


def get_company(company_id: int) -> Optional[Company]:
    with _get_conn() as conn:
        row = conn.execute("SELECT * FROM companies WHERE id = ?", (company_id,)).fetchone()
    return _row_to_company(row) if row else None


def get_company_by_slug(slug: str) -> Optional[Company]:
    with _get_conn() as conn:
        row = conn.execute("SELECT * FROM companies WHERE slug = ?", (slug,)).fetchone()
    return _row_to_company(row) if row else None


def get_all_industries() -> list[str]:
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT DISTINCT industry FROM companies WHERE industry IS NOT NULL AND industry != '' ORDER BY industry"
        ).fetchall()
    return [r["industry"] for r in rows]


def get_companies_by_status(status: CompanyStatus, limit: int = 100) -> list[Company]:
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM companies WHERE status = ? LIMIT ?", (status.value, limit)
        ).fetchall()
    return [_row_to_company(r) for r in rows]


def update_company_status(company_id: int, status) -> None:  # CompanyStatus or str
    status_val = status.value if isinstance(status, CompanyStatus) else status
    with _get_conn() as conn:
        conn.execute(
            "UPDATE companies SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (status_val, company_id),
        )


def _row_to_company(row: sqlite3.Row) -> Company:
    return Company(
        id=row["id"],
        slug=row["slug"],
        name=row["name"],
        website_url=row["website_url"],
        address=row["address"],
        city=row["city"],
        industry=row["industry"],
        contact_email=row["contact_email"],
        contact_first_name=row["contact_first_name"],
        contact_last_name=row["contact_last_name"],
        contact_job_title=row["contact_job_title"],
        company_linkedin_url=row["company_linkedin_url"],
        source=row["source"],
        employees=row["employees"],
        status=row["status"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


# --- Evaluation CRUD ---

def save_evaluation(evaluation: WebsiteEvaluation) -> None:
    with _get_conn() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO evaluations
                (company_id, lighthouse_performance, lighthouse_accessibility,
                 lighthouse_seo, lighthouse_best_practices, lighthouse_combined,
                 visual_score, visual_issues, mobile_responsive, is_bad)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            evaluation.company_id,
            evaluation.lighthouse_performance,
            evaluation.lighthouse_accessibility,
            evaluation.lighthouse_seo,
            evaluation.lighthouse_best_practices,
            evaluation.lighthouse_combined,
            evaluation.visual_score,
            json.dumps(evaluation.visual_issues),
            int(evaluation.mobile_responsive) if evaluation.mobile_responsive is not None else None,
            int(evaluation.is_bad),
        ))


def get_evaluation(company_id: int) -> Optional[WebsiteEvaluation]:
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM evaluations WHERE company_id = ? ORDER BY id DESC LIMIT 1",
            (company_id,)
        ).fetchone()
    if not row:
        return None
    return WebsiteEvaluation(
        id=row["id"],
        company_id=row["company_id"],
        lighthouse_performance=row["lighthouse_performance"],
        lighthouse_accessibility=row["lighthouse_accessibility"],
        lighthouse_seo=row["lighthouse_seo"],
        lighthouse_best_practices=row["lighthouse_best_practices"],
        lighthouse_combined=row["lighthouse_combined"],
        visual_score=row["visual_score"],
        visual_issues=json.loads(row["visual_issues"]) if row["visual_issues"] else [],
        mobile_responsive=bool(row["mobile_responsive"]) if row["mobile_responsive"] is not None else None,
        is_bad=bool(row["is_bad"]),
    )


# --- Scraped Content CRUD ---

def save_content(content: ExtractedContent) -> None:
    with _get_conn() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO scraped_content (company_id, content_json)
            VALUES (?, ?)
        """, (content.company_id, content.model_dump_json()))


def get_content(company_id: int) -> Optional[ExtractedContent]:
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM scraped_content WHERE company_id = ?", (company_id,)
        ).fetchone()
    if not row:
        return None
    return ExtractedContent.model_validate_json(row["content_json"])


# --- Generated Sites CRUD ---

def save_generated_site(site: GeneratedSite) -> None:
    with _get_conn() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO generated_sites
                (company_id, template_used, output_path, vercel_url, vercel_deployment_id)
            VALUES (?, ?, ?, ?, ?)
        """, (
            site.company_id, site.template_used, site.output_path,
            site.vercel_url, site.vercel_deployment_id,
        ))


def get_generated_site(company_id: int) -> Optional[GeneratedSite]:
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM generated_sites WHERE company_id = ?", (company_id,)
        ).fetchone()
    if not row:
        return None
    return GeneratedSite(
        id=row["id"],
        company_id=row["company_id"],
        template_used=row["template_used"],
        output_path=row["output_path"],
        vercel_url=row["vercel_url"],
        vercel_deployment_id=row["vercel_deployment_id"],
        generated_at=row["generated_at"],
    )


def update_site_vercel_url(company_id: int, vercel_url: str, deployment_id: str) -> None:
    with _get_conn() as conn:
        conn.execute(
            "UPDATE generated_sites SET vercel_url = ?, vercel_deployment_id = ? WHERE company_id = ?",
            (vercel_url, deployment_id, company_id),
        )


# --- Outreach Log ---

def log_outreach_export(company_id: int) -> None:
    with _get_conn() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO outreach_log (company_id, csv_exported_at)
            VALUES (?, CURRENT_TIMESTAMP)
        """, (company_id,))


def delete_company(company_id: int) -> None:
    with _get_conn() as conn:
        conn.execute("DELETE FROM outreach_log   WHERE company_id = ?", (company_id,))
        conn.execute("DELETE FROM generated_sites WHERE company_id = ?", (company_id,))
        conn.execute("DELETE FROM scraped_content WHERE company_id = ?", (company_id,))
        conn.execute("DELETE FROM evaluations     WHERE company_id = ?", (company_id,))
        conn.execute("DELETE FROM companies        WHERE id = ?",         (company_id,))


def get_unexported_company_ids(limit: int = 100) -> list[int]:
    with _get_conn() as conn:
        rows = conn.execute("""
            SELECT c.id FROM companies c
            LEFT JOIN outreach_log o ON c.id = o.company_id
            WHERE c.status = 'deployed' AND o.id IS NULL
            LIMIT ?
        """, (limit,)).fetchall()
    return [r["id"] for r in rows]
