from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel


class CompanyStatus(str, Enum):
    DISCOVERED = "discovered"
    EVALUATED = "evaluated"
    SCRAPED = "scraped"
    GENERATED = "generated"
    DEPLOYED = "deployed"
    SENT = "sent"
    SKIPPED = "skipped"  # good website, no action needed


class Company(BaseModel):
    id: Optional[int] = None
    slug: str
    name: str
    website_url: str
    address: Optional[str] = None
    city: Optional[str] = None
    industry: Optional[str] = None
    contact_email: Optional[str] = None
    contact_first_name: Optional[str] = None
    contact_last_name: Optional[str] = None
    contact_job_title: Optional[str] = None
    company_linkedin_url: Optional[str] = None
    source: Optional[str] = None
    employees: Optional[int] = None
    status: CompanyStatus = CompanyStatus.DISCOVERED
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"use_enum_values": True}
