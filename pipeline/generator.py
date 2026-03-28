from __future__ import annotations

"""
AI-powered website generator.

Uses Claude to generate a complete React site from a design prompt + company data.
Replaces the old Astro template system.
"""

import json
import re
import shutil
from pathlib import Path

import anthropic
import httpx

import db
from config import settings
from models.company import CompanyStatus
from models.content import ExtractedContent, GeneratedSite


# ── Prompt loading ────────────────────────────────────────────────────────────

SERVICE_PROMPTS = ["service-clean", "scholar-lite", "astroflow", "fitzone"]

SERVICE_INDUSTRIES = {
    "construction", "real estate", "painting", "plumbing", "electrical",
    "landscaping", "renovation", "cleaning", "handyman", "roofing", "hvac",
    "carpentry", "contracting", "interior design", "architecture",
    "manufacturing", "automotive", "maintenance", "repair",
}

SERVICE_KEYWORDS = (
    "schilder", "loodgieter", "aannemer", "bouw", "klus", "installat",
    "tuin", "dak", "schoonmaak", "renovatie", "makelaar", "vastgoed",
    "elektr", "timmer", "monteur", "onderhoud", "reparatie",
    "contractor", "painter", "plumber", "builder", "roofer", "cleaner",
)


def select_prompt(content: ExtractedContent) -> str:
    """Select the best design prompt for a company based on industry signals."""
    import random

    prompts_dir = settings.PROMPTS_DIR
    available = [p.stem for p in prompts_dir.glob("*.md")]

    if not available:
        raise FileNotFoundError(f"No design prompts found in {prompts_dir}")
    if len(available) == 1:
        return available[0]

    # Check if this is a service/trades business → pick from service prompts
    industry_text = (content.industry or "").lower()
    company_text = (content.company_name or "").lower()
    combined = f"{industry_text} {company_text}"

    is_service = industry_text in SERVICE_INDUSTRIES
    if not is_service:
        for kw in SERVICE_KEYWORDS:
            if kw in combined:
                is_service = True
                break

    if is_service:
        candidates = [p for p in SERVICE_PROMPTS if p in available]
        if candidates:
            return random.choice(candidates)

    # Default to evr-dark (premium/corporate)
    if "evr-dark" in available:
        return "evr-dark"

    return available[0]


def load_prompt(name: str) -> str:
    """Load a design prompt markdown file, stripping YAML frontmatter."""
    path = settings.PROMPTS_DIR / f"{name}.md"
    if not path.exists():
        raise FileNotFoundError(f"Design prompt not found: {path}")

    text = path.read_text(encoding="utf-8")

    # Strip YAML frontmatter (--- ... ---)
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            text = parts[2].strip()

    return text


# ── Image downloading (kept from old system) ─────────────────────────────────

def _download_image(url: str, dest: Path) -> bool:
    """Download a single image URL to dest. Returns True on success."""
    try:
        resp = httpx.get(url, timeout=15, follow_redirects=True)
        resp.raise_for_status()
        content_type = resp.headers.get("content-type", "")
        if not content_type.startswith("image/"):
            return False
        dest.write_bytes(resp.content)
        return True
    except Exception as e:
        print(f"[generator] Failed to download {url}: {e}")
        return False


def download_images(content: ExtractedContent, site_dir: Path) -> dict:
    """Download all images from the old website into public/images/."""
    images_dir = site_dir / "public" / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    url_to_local = {}
    to_download = []

    if content.logo_url:
        to_download.append(("logo", content.logo_url))
    if content.hero_image_url:
        to_download.append(("hero", content.hero_image_url))
    for i, url in enumerate(content.gallery_image_urls):
        to_download.append((f"gallery_{i+1}", url))
    for i, member in enumerate(content.team_members):
        if member.photo_url:
            to_download.append((f"team_{i+1}", member.photo_url))
    for i, project in enumerate(content.projects):
        if project.image_url:
            to_download.append((f"project_{i+1}", project.image_url))
    for i, news in enumerate(content.news_items):
        if news.image_url:
            to_download.append((f"news_{i+1}", news.image_url))

    for name, url in to_download:
        ext = Path(url.split("?")[0]).suffix or ".jpg"
        if ext.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".avif"}:
            ext = ".jpg"
        filename = f"{name}{ext}"
        dest = images_dir / filename
        if _download_image(url, dest):
            local_path = f"/images/{filename}"
            url_to_local[url] = local_path
            print(f"[generator] Downloaded {name}: {local_path}")

    return url_to_local


# ── Company JSON building (kept from old system) ─────────────────────────────

def build_company_json(content: ExtractedContent, url_to_local: dict) -> dict:
    """Map ExtractedContent to the shared company.json schema."""

    def local(url):
        if not url:
            return None
        return url_to_local.get(url, url)

    services = [
        {"name": s.name, "description": s.description}
        for s in content.services
    ]
    testimonials = [
        {"author": t.author, "text": t.text, "rating": t.rating}
        for t in content.testimonials
    ]
    team_members = [
        {"name": m.name, "role": m.role, "photo": local(m.photo_url)}
        for m in content.team_members
    ]
    faqs = [
        {"question": f.question, "answer": f.answer}
        for f in content.faqs
    ]
    gallery = [local(u) for u in content.gallery_image_urls if local(u)]
    projects = [
        {
            "title": p.title, "description": p.description,
            "image": local(p.image_url), "year": p.year, "location": p.location,
        }
        for p in content.projects
    ]
    news_items = [
        {"title": n.title, "summary": n.summary, "date": n.date, "image": local(n.image_url)}
        for n in content.news_items
    ]

    return {
        "name": content.company_name,
        "tagline": content.tagline or f"Professionele diensten van {content.company_name}",
        "description": content.description or "",
        "industry": content.industry,
        "founded_year": content.founded_year,
        "services": services,
        "contact": {
            "phone": content.phone,
            "email": content.email,
            "address": content.address,
            "city": content.city,
        },
        "social": {
            "linkedin": content.social_links.linkedin,
            "instagram": content.social_links.instagram,
            "facebook": content.social_links.facebook,
            "twitter": content.social_links.twitter,
        },
        "hero_image": local(content.hero_image_url),
        "logo": local(content.logo_url),
        "gallery": gallery,
        "testimonials": testimonials,
        "team": team_members,
        "faqs": faqs,
        "opening_hours": content.opening_hours,
        "certifications": content.certifications,
        "projects": projects,
        "news": news_items,
    }


# ── Site directory setup ──────────────────────────────────────────────────────

def prepare_site_directory(slug: str) -> Path:
    """Copy the scaffold to output/{slug}/."""
    scaffold_dir = settings.SCAFFOLD_DIR
    if not scaffold_dir.exists():
        raise FileNotFoundError(f"Scaffold not found at {scaffold_dir}")

    output_dir = settings.OUTPUT_DIR / slug
    if output_dir.exists():
        shutil.rmtree(output_dir)

    shutil.copytree(
        scaffold_dir,
        output_dir,
        ignore=shutil.ignore_patterns("node_modules", "dist", ".git"),
    )

    # Symlink node_modules from scaffold for fast builds
    scaffold_nm = scaffold_dir / "node_modules"
    output_nm = output_dir / "node_modules"
    if scaffold_nm.exists() and not output_nm.exists():
        output_nm.symlink_to(scaffold_nm.resolve())

    return output_dir


def inject_content(site_dir: Path, company_json: dict) -> None:
    """Write company.json into the site's data directory."""
    data_dir = site_dir / "src" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "company.json").write_text(
        json.dumps(company_json, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ── AI generation ─────────────────────────────────────────────────────────────

GENERATION_SYSTEM = """You are an expert React/TypeScript frontend developer. Generate a complete single-page React website based on the design specification below.

CRITICAL OUTPUT FORMAT:
- Output each file as a fenced code block with the FULL FILE PATH as the info string
- Example:
```src/App.tsx
import React from 'react'
// ... code
```
- Generate at minimum: src/App.tsx
- Also generate any component files imported by App (e.g., src/components/HeroSection.tsx)
- You MAY also generate these files to override scaffold defaults:
  - tailwind.config.js (to add custom theme, fonts, keyframes)
  - src/index.css (to add CSS custom properties, font imports)
  - index.html (to add Google Font links in <head>)

DATA CONTRACT:
- Company data is available at: import data from './data/company.json' (from App.tsx) or '../data/company.json' (from components/)
- The data object has these fields: name, tagline, description, industry, founded_year, services[], contact{phone,email,address,city}, social{linkedin,instagram,facebook,twitter}, hero_image, logo, gallery[], testimonials[{author,text,rating}], team[{name,role,photo}], faqs[{question,answer}], opening_hours, certifications[], projects[{title,description,image,year,location}], news[{title,summary,date,image}]
- ALL text content must come from the company data — never hardcode placeholder text
- If a data field is null/empty/missing, gracefully omit that section or show a sensible fallback
- For images: use data.hero_image, data.logo, data.gallery[], data.team[].photo, data.projects[].image — these are local paths like "/images/hero.jpg"

RULES:
- All components must be TypeScript (.tsx)
- Use Tailwind CSS classes for all styling
- Use Framer Motion for animations as specified
- Use lucide-react for icons
- For HLS video: use hls.js with a useEffect hook. If no HLS URL in data, use a static image or gradient fallback.
- The site must be a single-page application (no routing)
- Make it fully responsive (mobile-first)
- Keep the EXACT design system, spacing, typography, and animation patterns from the specification

DESIGN SPECIFICATION:
"""


def generate_components_with_claude(prompt_text: str, company_json: dict) -> str:
    """Call Claude to generate React components from design prompt + company data."""
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    system_message = GENERATION_SYSTEM + prompt_text

    # Summarize available data for the user message
    data_summary = []
    data_summary.append(f"Company: {company_json['name']}")
    data_summary.append(f"Industry: {company_json.get('industry', 'N/A')}")
    data_summary.append(f"Tagline: {company_json.get('tagline', 'N/A')}")
    data_summary.append(f"Services: {len(company_json.get('services', []))}")
    data_summary.append(f"Testimonials: {len(company_json.get('testimonials', []))}")
    data_summary.append(f"Team members: {len(company_json.get('team', []))}")
    data_summary.append(f"Projects: {len(company_json.get('projects', []))}")
    data_summary.append(f"FAQs: {len(company_json.get('faqs', []))}")
    data_summary.append(f"Has hero image: {bool(company_json.get('hero_image'))}")
    data_summary.append(f"Has logo: {bool(company_json.get('logo'))}")
    data_summary.append(f"Gallery images: {len(company_json.get('gallery', []))}")

    user_message = f"""Generate a complete React website for this company.

Data summary:
{chr(10).join(data_summary)}

Full company data (this is what's in company.json):
```json
{json.dumps(company_json, indent=2, ensure_ascii=False)}
```

Generate all the files now. Remember: output each file as a code block with the file path as the info string."""

    print(f"[generator] Calling Claude ({settings.GENERATION_MODEL}) to generate site...")
    message = client.messages.create(
        model=settings.GENERATION_MODEL,
        max_tokens=settings.GENERATION_MAX_TOKENS,
        system=system_message,
        messages=[{"role": "user", "content": user_message}],
    )

    response_text = message.content[0].text
    print(f"[generator] Claude response: {message.usage.input_tokens} input, {message.usage.output_tokens} output tokens")
    return response_text


def parse_generated_files(response_text: str) -> list[tuple[str, str]]:
    """Extract (filepath, code) pairs from Claude's fenced code blocks."""
    # Match ```filepath\n...code...\n```
    pattern = r'```([^\n`]+)\n([\s\S]*?)```'
    matches = re.findall(pattern, response_text)

    files = []
    for filepath, code in matches:
        filepath = filepath.strip()
        # Skip bare language tags (tsx, json, css, etc.)
        if '/' not in filepath and '.' not in filepath:
            continue
        # Skip if it looks like a language tag with a space (e.g., "tsx ")
        if filepath in {"tsx", "ts", "json", "css", "html", "js", "jsx"}:
            continue
        filepath = filepath.lstrip('/')
        files.append((filepath, code.strip()))

    return files


def write_generated_files(site_dir: Path, files: list[tuple[str, str]]) -> int:
    """Write parsed files to the site directory. Returns count of files written."""
    written = 0
    for filepath, code in files:
        full_path = site_dir / filepath
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(code, encoding="utf-8")
        print(f"[generator] Wrote {filepath}")
        written += 1
    return written


# ── Main orchestration ────────────────────────────────────────────────────────

def generate_site(company_id: int, prompt_name: str | None = None) -> GeneratedSite:
    """Full AI generation flow: select prompt, generate React site, inject content."""
    company = db.get_company(company_id)
    if not company:
        raise ValueError(f"Company {company_id} not found")

    content = db.get_content(company_id)
    if not content:
        raise ValueError(f"No scraped content for company {company_id}")

    # 1. Select and load design prompt
    if not prompt_name:
        prompt_name = select_prompt(content)
    prompt_text = load_prompt(prompt_name)
    print(f"[generator] Using design prompt: {prompt_name}")

    # 2. Prepare site directory (copy scaffold)
    site_dir = prepare_site_directory(company.slug)
    print(f"[generator] Site directory prepared at {site_dir}")

    # 3. Download images from old site
    print(f"[generator] Downloading images from old site...")
    url_to_local = download_images(content, site_dir)
    print(f"[generator] {len(url_to_local)} images downloaded")

    # 4. Build and inject company.json
    company_json = build_company_json(content, url_to_local)
    inject_content(site_dir, company_json)

    # 5. Generate React components with Claude
    response = generate_components_with_claude(prompt_text, company_json)

    # 6. Parse and write generated files
    files = parse_generated_files(response)
    if not files:
        raise ValueError("Claude returned no parseable files. Generation failed.")

    has_app = any("App.tsx" in fp for fp, _ in files)
    if not has_app:
        raise ValueError("Claude did not generate src/App.tsx. Generation failed.")

    # Filter out files that would break the scaffold (keep scaffold's package.json, tsconfig)
    scaffold_protected = {"package.json", "tsconfig.json", "tsconfig.node.json", "vite.config.ts", "postcss.config.js"}
    files = [(fp, code) for fp, code in files if fp not in scaffold_protected]

    written = write_generated_files(site_dir, files)
    print(f"[generator] {written} files generated by Claude")

    # 7. Save to database
    site = GeneratedSite(
        company_id=company_id,
        template_used=prompt_name,
        output_path=str(site_dir),
    )
    db.save_generated_site(site)
    db.update_company_status(company_id, CompanyStatus.GENERATED)
    print(f"[generator] Site ready at {site_dir}")
    return site


def run_generate(company_id: int, prompt_name: str | None = None) -> None:
    generate_site(company_id, prompt_name=prompt_name)
