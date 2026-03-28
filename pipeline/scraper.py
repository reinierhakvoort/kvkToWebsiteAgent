"""
Content extraction using Firecrawl CLI.

Runs `npx firecrawl-cli scrape <url> --format markdown --only-main-content`
as a subprocess, then uses Claude to parse the markdown into structured content.
"""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import anthropic

import db
from config import settings
from models.company import CompanyStatus
from models.content import ExtractedContent, FAQ, NewsItem, Project, Service, SocialLinks, TeamMember, Testimonial

SCRAPE_TIMEOUT = 60  # seconds

EXTRACTION_PROMPT = """
Extract ALL structured business information from this website content (in markdown format).
Return ONLY valid JSON matching exactly this schema — use null or [] for missing fields:

{
  "company_name": "<business name>",
  "tagline": "<short catchy tagline or slogan, or null>",
  "description": "<main company description or about text, max 400 chars>",
  "services": [{"name": "<service name>", "description": "<brief description, max 120 chars>"}],
  "phone": "<phone number or null>",
  "email": "<contact email or null>",
  "address": "<street address or null>",
  "city": "<city name or null>",
  "logo_url": "<absolute logo image URL or null>",
  "hero_image_url": "<absolute main hero/banner image URL or null>",
  "gallery_image_urls": ["<absolute image URL>"],
  "testimonials": [{"author": "<name>", "text": "<quote text>", "rating": <1-5 or null>}],
  "team_members": [{"name": "<name>", "role": "<job title>", "photo_url": "<absolute URL or null>"}],
  "faqs": [{"question": "<question>", "answer": "<answer>"}],
  "opening_hours": "<opening hours as a single readable string, e.g. 'Ma-Vr: 08:00-17:00, Za: 09:00-13:00', or null>",
  "certifications": ["<certification or quality mark name>"],
  "projects": [{"title": "<project name>", "description": "<what was done, max 150 chars>", "image_url": "<absolute URL or null>", "year": <year as int or null>, "location": "<city or area or null>"}],
  "news_items": [{"title": "<article/news title>", "summary": "<brief summary, max 150 chars>", "date": "<date string or null>", "image_url": "<absolute URL or null>"}],
  "social": {
    "linkedin": "<URL or null>",
    "instagram": "<URL or null>",
    "facebook": "<URL or null>",
    "twitter": "<URL or null>"
  },
  "industry": "<industry/sector description or null>",
  "founded_year": <year as integer or null>
}

Rules:
- Extract ALL services found on the page, up to 10 maximum
- Extract ALL testimonials/reviews found, up to 6 maximum
- Extract ALL team members found, up to 8 maximum
- Extract ALL FAQ items found, up to 8 maximum
- Extract ALL projects/portfolio/completed work found, up to 8 maximum
- Extract ALL news/blog/updates found, up to 6 maximum
- Extract ALL gallery/portfolio images found, up to 8 URLs maximum
- Image URLs must be absolute (starting with http:// or https://) — skip relative paths
- Keep description concise and professional (in the original language)
- Extract only what is explicitly present — do not invent data
""".strip()


def scrape_with_firecrawl_cli(url: str) -> Optional[str]:
    """
    Run firecrawl-cli scrape and return markdown content.
    """
    npx = shutil.which("npx")
    if not npx:
        print("[scraper] npx not found")
        return None

    env = {**os.environ.copy(), "FIRECRAWL_API_KEY": settings.FIRECRAWL_API_KEY}

    try:
        result = subprocess.run(
            [
                npx, "firecrawl-cli", "scrape", url,
                "--format", "markdown",
                "--only-main-content",
            ],
            capture_output=True,
            text=True,
            timeout=SCRAPE_TIMEOUT,
            env=env,
        )
    except subprocess.TimeoutExpired:
        print(f"[scraper] Timeout scraping {url}")
        return None
    except FileNotFoundError:
        print("[scraper] npx not found")
        return None

    output = result.stdout.strip()
    if not output:
        print(f"[scraper] Empty output for {url}: {result.stderr[:200]}")
        return None

    # Strip the "Scrape ID: xxx" header line firecrawl-cli prepends
    lines = output.split("\n")
    if lines and lines[0].startswith("Scrape ID:"):
        output = "\n".join(lines[1:]).strip()

    # Detect bot protection
    if any(phrase in output.lower() for phrase in ["just a moment", "checking your browser", "ddos-guard", "enable javascript"]):
        print(f"[scraper] Bot protection detected on {url}")
        return None

    return output


def extract_content_with_claude(company_id: int, company_name: str, markdown: str) -> ExtractedContent:
    """Parse raw markdown into structured ExtractedContent using Claude."""
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    truncated = markdown[:8000] if len(markdown) > 8000 else markdown

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": f"{EXTRACTION_PROMPT}\n\n---\n\nWebsite content:\n{truncated}",
        }],
    )

    raw = message.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        print("[scraper] Claude returned invalid JSON, using fallback")
        parsed = {}

    services = [
        Service(name=s.get("name", ""), description=s.get("description", ""))
        for s in parsed.get("services", [])
    ][:10]

    testimonials = [
        Testimonial(author=t.get("author", ""), text=t.get("text", ""), rating=t.get("rating"))
        for t in parsed.get("testimonials", [])
    ][:6]

    team_members = [
        TeamMember(name=m.get("name", ""), role=m.get("role", ""), photo_url=m.get("photo_url"))
        for m in parsed.get("team_members", [])
    ][:8]

    faqs = [
        FAQ(question=f.get("question", ""), answer=f.get("answer", ""))
        for f in parsed.get("faqs", [])
    ][:8]

    projects = [
        Project(
            title=p.get("title", ""),
            description=p.get("description", ""),
            image_url=p.get("image_url") if isinstance(p.get("image_url"), str) and p.get("image_url", "").startswith("http") else None,
            year=p.get("year"),
            location=p.get("location"),
        )
        for p in parsed.get("projects", [])
    ][:8]

    news_items = [
        NewsItem(
            title=n.get("title", ""),
            summary=n.get("summary", ""),
            date=n.get("date"),
            image_url=n.get("image_url") if isinstance(n.get("image_url"), str) and n.get("image_url", "").startswith("http") else None,
        )
        for n in parsed.get("news_items", [])
    ][:6]

    # Only keep absolute image URLs
    raw_gallery = parsed.get("gallery_image_urls", [])
    gallery_image_urls = [u for u in raw_gallery if isinstance(u, str) and u.startswith("http")][:8]

    social_raw = parsed.get("social", {})
    social = SocialLinks(
        linkedin=social_raw.get("linkedin"),
        instagram=social_raw.get("instagram"),
        facebook=social_raw.get("facebook"),
        twitter=social_raw.get("twitter"),
    )

    return ExtractedContent(
        company_id=company_id,
        company_name=parsed.get("company_name") or company_name,
        tagline=parsed.get("tagline"),
        description=(parsed.get("description") or "")[:400],
        services=services,
        phone=parsed.get("phone"),
        email=parsed.get("email"),
        address=parsed.get("address"),
        city=parsed.get("city"),
        logo_url=parsed.get("logo_url"),
        hero_image_url=parsed.get("hero_image_url"),
        gallery_image_urls=gallery_image_urls,
        testimonials=testimonials,
        team_members=team_members,
        faqs=faqs,
        opening_hours=parsed.get("opening_hours"),
        certifications=parsed.get("certifications", []),
        projects=projects,
        news_items=news_items,
        social_links=social,
        industry=parsed.get("industry"),
        founded_year=parsed.get("founded_year"),
    )


def scrape_company(company_id: int) -> Optional[ExtractedContent]:
    """Full scrape flow for a single company."""
    company = db.get_company(company_id)
    if not company:
        print(f"[scraper] Company {company_id} not found")
        return None

    if not settings.FIRECRAWL_API_KEY:
        print("[scraper] No FIRECRAWL_API_KEY configured")
        return None

    print(f"[scraper] Scraping {company.name} ({company.website_url})")
    markdown = scrape_with_firecrawl_cli(company.website_url)

    if not markdown:
        print(f"[scraper] No content from {company.website_url}")
        return None

    print(f"[scraper] Got {len(markdown)} chars, extracting with Claude...")
    content = extract_content_with_claude(company_id, company.name, markdown)
    db.save_content(content)
    db.update_company_status(company_id, CompanyStatus.SCRAPED)
    print(f"[scraper] Done: {len(content.services)} services, {len(content.testimonials)} testimonials")
    return content


def run_scrape(company_id: int) -> None:
    scrape_company(company_id)
