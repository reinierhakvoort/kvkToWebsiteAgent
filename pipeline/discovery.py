from __future__ import annotations

"""
CSV lead list importer.

Replaces KVK API discovery — imports companies from CSV files exported
from LinkedIn, Apollo, or other lead sources. Auto-detects column format.
"""

import csv
import re
from pathlib import Path
from urllib.parse import urlparse

import db
from config import settings
from models.company import Company
from pipeline.csv_profiles import detect_profile, get_profile_by_name, resolve_columns
from pipeline.slugify import generate_slug


def _normalize_url(url: str) -> str:
    """Ensure URL has a scheme."""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def _normalize_url_for_dedup(url: str) -> str:
    """Normalize a URL for deduplication (strip scheme, www, trailing slash)."""
    url = url.lower().strip()
    url = re.sub(r"^https?://", "", url)
    url = re.sub(r"^www\.", "", url)
    url = url.rstrip("/")
    return url


SENIORITY_KEYWORDS = {
    "ceo": 10, "founder": 10, "oprichter": 10, "eigenaar": 10, "owner": 10,
    "director": 8, "directeur": 8, "managing": 8,
    "vp": 6, "head": 6, "hoofd": 6,
    "manager": 4,
}


def _seniority_score(job_title: str | None) -> int:
    """Score a job title by seniority — higher is more senior."""
    if not job_title:
        return 0
    title_lower = job_title.lower()
    for keyword, score in SENIORITY_KEYWORDS.items():
        if keyword in title_lower:
            return score
    return 1


def _parse_employees(value: str | None) -> int | None:
    """Parse employee count from various formats."""
    if not value:
        return None
    value = str(value).strip()
    # Try plain integer
    try:
        return int(value)
    except ValueError:
        pass
    # Try range like "11-50" → take midpoint
    m = re.match(r"(\d+)\s*[-–]\s*(\d+)", value)
    if m:
        return (int(m.group(1)) + int(m.group(2))) // 2
    # Try extracting first number
    m = re.search(r"(\d+)", value)
    if m:
        return int(m.group(1))
    return None


def _read_csv(csv_path: str) -> tuple[list[str], list[dict]]:
    """Read a CSV file, handling BOM and encoding variants."""
    path = Path(csv_path)
    for encoding in ["utf-8-sig", "utf-8", "latin-1"]:
        try:
            with open(path, newline="", encoding=encoding) as f:
                reader = csv.DictReader(f)
                headers = reader.fieldnames or []
                rows = list(reader)
                return headers, rows
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Could not decode CSV file: {csv_path}")


def import_csv(csv_path: str, profile_name: str | None = None) -> list[Company]:
    """
    Import companies from a CSV lead list.

    Detects column format automatically (or uses specified profile).
    Deduplicates by website URL, keeping the best contact per company.
    """
    headers, rows = _read_csv(csv_path)

    if not headers or not rows:
        print("[import] Empty CSV file")
        return []

    # Detect or load column profile
    if profile_name:
        profile = get_profile_by_name(profile_name)
    else:
        profile = detect_profile(headers)
    print(f"[import] Using column profile: {profile.name}")

    # Resolve column names
    col = resolve_columns(headers, profile)
    print(f"[import] Mapped columns: { {k: v for k, v in col.items() if v} }")

    if not col["company_name"] and not col["website"]:
        print("[import] ERROR: Cannot find company name or website columns")
        return []

    # Parse rows and deduplicate by website URL
    # Key: normalized website URL → best (company_data, seniority_score)
    seen: dict[str, tuple[dict, int]] = {}

    for row in rows:
        company_name = (row.get(col["company_name"]) or "").strip() if col["company_name"] else ""
        website = (row.get(col["website"]) or "").strip() if col["website"] else ""

        if not company_name and not website:
            continue

        # Use website URL as dedup key, fallback to company name
        if website:
            dedup_key = _normalize_url_for_dedup(website)
        else:
            dedup_key = company_name.lower()

        first_name = (row.get(col["first_name"]) or "").strip() if col["first_name"] else ""
        last_name = (row.get(col["last_name"]) or "").strip() if col["last_name"] else ""
        email = (row.get(col["email"]) or "").strip() if col["email"] else ""
        job_title = (row.get(col["job_title"]) or "").strip() if col["job_title"] else ""
        industry = (row.get(col["industry"]) or "").strip() if col["industry"] else ""
        employees_raw = (row.get(col["employees"]) or "").strip() if col["employees"] else ""
        city = (row.get(col["city"]) or "").strip() if col["city"] else ""
        address = (row.get(col["address"]) or "").strip() if col["address"] else ""
        company_linkedin = (row.get(col["company_linkedin_url"]) or "").strip() if col["company_linkedin_url"] else ""

        score = _seniority_score(job_title)
        if email:
            score += 5  # Prefer contacts with email

        company_data = {
            "name": company_name,
            "website": website,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "job_title": job_title,
            "industry": industry,
            "employees_raw": employees_raw,
            "city": city,
            "address": address,
            "company_linkedin": company_linkedin,
        }

        if dedup_key not in seen or score > seen[dedup_key][1]:
            seen[dedup_key] = (company_data, score)

    # Build Company objects
    companies: list[Company] = []
    for company_data, _ in seen.values():
        name = company_data["name"]
        website = company_data["website"]

        if not name:
            # Derive name from website domain
            try:
                name = urlparse(_normalize_url(website)).netloc.replace("www.", "").split(".")[0].title()
            except Exception:
                name = "Unknown"

        employees = _parse_employees(company_data["employees_raw"])

        # Apply employee filter if configured and value is available
        if employees is not None:
            if not (settings.MIN_EMPLOYEES <= employees <= settings.MAX_EMPLOYEES):
                continue

        slug = generate_slug(name, company_data["city"] or None)
        website_url = _normalize_url(website) if website else ""

        # Detect source from column profile or LinkedIn URL presence
        source = "linkedin" if company_data["company_linkedin"] else None

        companies.append(Company(
            slug=slug,
            name=name,
            website_url=website_url,
            address=company_data["address"] or None,
            city=company_data["city"] or None,
            industry=company_data["industry"] or None,
            contact_email=company_data["email"] or None,
            contact_first_name=company_data["first_name"] or None,
            contact_last_name=company_data["last_name"] or None,
            contact_job_title=company_data["job_title"] or None,
            company_linkedin_url=company_data["company_linkedin"] or None,
            source=source,
            employees=employees,
        ))

    return companies


def save_companies(companies: list[Company]) -> int:
    saved = 0
    for company in companies:
        db.upsert_company(company)
        saved += 1
    return saved


def run_import(csv_path: str, profile: str | None = None) -> None:
    """Import leads from a CSV file into the database."""
    print(f"[import] Reading {csv_path}...")
    companies = import_csv(csv_path, profile_name=profile)
    print(f"[import] Found {len(companies)} unique companies")
    saved = save_companies(companies)
    print(f"[import] Saved {saved} companies to database")
    for c in companies:
        print(f"  - {c.name} ({c.slug}) | {c.website_url} | {c.employees or '?'} employees")
