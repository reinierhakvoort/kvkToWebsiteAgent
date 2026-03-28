from __future__ import annotations

"""
Column mapping profiles for CSV lead list imports.

Auto-detects CSV format (LinkedIn, Apollo, generic) by scoring headers
against known profiles.
"""

from dataclasses import dataclass, field


@dataclass
class ColumnProfile:
    name: str
    company_name: list[str] = field(default_factory=list)
    website: list[str] = field(default_factory=list)
    first_name: list[str] = field(default_factory=list)
    last_name: list[str] = field(default_factory=list)
    email: list[str] = field(default_factory=list)
    job_title: list[str] = field(default_factory=list)
    industry: list[str] = field(default_factory=list)
    employees: list[str] = field(default_factory=list)
    city: list[str] = field(default_factory=list)
    country: list[str] = field(default_factory=list)
    address: list[str] = field(default_factory=list)
    company_linkedin_url: list[str] = field(default_factory=list)
    person_linkedin_url: list[str] = field(default_factory=list)
    summary: list[str] = field(default_factory=list)


LINKEDIN_PROFILE = ColumnProfile(
    name="linkedin",
    company_name=["Company"],
    website=["Company website"],
    first_name=["First name"],
    last_name=["Last name"],
    email=["Find Email"],
    job_title=["Job title"],
    industry=["Company industries"],
    employees=["Employees"],
    city=["City"],
    country=["Country"],
    address=["Full address"],
    company_linkedin_url=["Company LinkedIn URL"],
    person_linkedin_url=["LinkedIn URL"],
    summary=["Summary"],
)

APOLLO_PROFILE = ColumnProfile(
    name="apollo",
    company_name=["Company Name", "Company"],
    website=["Website", "Company Website"],
    first_name=["First Name"],
    last_name=["Last Name"],
    email=["Email", "Work Email"],
    job_title=["Title", "Job Title"],
    industry=["Industry"],
    employees=["# Employees", "Employees"],
    city=["City", "Company City"],
    country=["Country", "Company Country"],
    address=["Address", "Company Address"],
    company_linkedin_url=["Company LinkedIn Url", "Company Linkedin Url"],
    person_linkedin_url=["Person Linkedin Url", "LinkedIn Url"],
    summary=["Summary"],
)

GENERIC_PROFILE = ColumnProfile(
    name="generic",
    company_name=["company_name", "company", "bedrijf", "bedrijfsnaam", "organization"],
    website=["website", "website_url", "url", "company_website", "site"],
    first_name=["first_name", "firstname", "voornaam", "first"],
    last_name=["last_name", "lastname", "achternaam", "last"],
    email=["email", "e-mail", "contact_email", "mail"],
    job_title=["job_title", "title", "functie", "role", "position"],
    industry=["industry", "sector", "branche"],
    employees=["employees", "company_size", "size", "werknemers"],
    city=["city", "stad", "plaats", "location"],
    country=["country", "land"],
    address=["address", "adres", "full_address"],
    company_linkedin_url=["company_linkedin_url", "linkedin_company", "company_linkedin"],
    person_linkedin_url=["linkedin_url", "linkedin", "person_linkedin"],
    summary=["summary", "description", "samenvatting", "about"],
)

ALL_PROFILES = [LINKEDIN_PROFILE, APOLLO_PROFILE, GENERIC_PROFILE]


def _match_column(headers_lower: dict[str, str], candidates: list[str]) -> str | None:
    """Find the first matching column from candidates. Returns the original header name."""
    for candidate in candidates:
        candidate_lower = candidate.lower()
        if candidate_lower in headers_lower:
            return headers_lower[candidate_lower]
    return None


def _score_profile(headers: list[str], profile: ColumnProfile) -> int:
    """Score how well a profile matches the given CSV headers."""
    headers_lower = {h.lower(): h for h in headers}
    score = 0
    for field_name in ["company_name", "website", "first_name", "last_name", "email",
                       "job_title", "industry", "employees", "city", "country", "address",
                       "company_linkedin_url", "person_linkedin_url", "summary"]:
        candidates = getattr(profile, field_name)
        if _match_column(headers_lower, candidates):
            score += 1
    return score


def detect_profile(headers: list[str]) -> ColumnProfile:
    """Auto-detect the best matching column profile for the CSV headers."""
    best_profile = GENERIC_PROFILE
    best_score = 0
    for profile in ALL_PROFILES:
        score = _score_profile(headers, profile)
        if score > best_score:
            best_score = score
            best_profile = profile
    return best_profile


def get_profile_by_name(name: str) -> ColumnProfile:
    """Get a specific profile by name."""
    for profile in ALL_PROFILES:
        if profile.name == name:
            return profile
    raise ValueError(f"Unknown profile: {name}. Available: {[p.name for p in ALL_PROFILES]}")


def resolve_columns(headers: list[str], profile: ColumnProfile) -> dict[str, str | None]:
    """Resolve all field names to actual CSV column names using the given profile."""
    headers_lower = {h.lower(): h for h in headers}
    return {
        field_name: _match_column(headers_lower, getattr(profile, field_name))
        for field_name in ["company_name", "website", "first_name", "last_name", "email",
                           "job_title", "industry", "employees", "city", "country", "address",
                           "company_linkedin_url", "person_linkedin_url", "summary"]
    }
