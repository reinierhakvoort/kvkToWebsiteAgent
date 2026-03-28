"""
Website evaluation via Lighthouse CLI + Firecrawl screenshot + Claude Vision.

Fully autonomous — no MCP orchestration needed.
Runs lighthouse and firecrawl-cli as subprocesses.
"""

import base64
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import anthropic

import db
from config import THRESHOLDS, settings
from models.company import Company, CompanyStatus
from models.evaluation import LighthouseResult, ScreenshotAnalysis, WebsiteEvaluation

LIGHTHOUSE_TIMEOUT = 120  # seconds
SCREENSHOT_TIMEOUT = 60   # seconds


def _npx() -> str:
    """Return full path to npx."""
    path = shutil.which("npx")
    if not path:
        raise FileNotFoundError("npx not found — is Node.js installed?")
    return path


def run_lighthouse(url: str) -> Optional[LighthouseResult]:
    """Run Lighthouse CLI and return parsed scores. Uses --output-path to avoid stdout truncation."""
    print(f"[evaluator] Running Lighthouse on {url}...")
    try:
        npx = _npx()
    except FileNotFoundError as e:
        print(f"[evaluator] {e}")
        return None

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        output_path = f.name

    try:
        result = subprocess.run(
            [
                npx, "lighthouse", url,
                "--output", "json",
                "--output-path", output_path,
                "--quiet",
                "--chrome-flags=--headless --no-sandbox --disable-gpu",
                "--only-categories=performance,accessibility,seo,best-practices",
            ],
            capture_output=True,
            text=True,
            timeout=LIGHTHOUSE_TIMEOUT,
            env=os.environ.copy(),
        )

        if not Path(output_path).exists() or Path(output_path).stat().st_size == 0:
            print(f"[evaluator] Lighthouse produced no output: {result.stderr[:200]}")
            return None

        with open(output_path) as f:
            data = json.load(f)

        cats = data["categories"]
        return LighthouseResult(
            performance=round((cats.get("performance", {}).get("score") or 0) * 100, 1),
            accessibility=round((cats.get("accessibility", {}).get("score") or 0) * 100, 1),
            seo=round((cats.get("seo", {}).get("score") or 0) * 100, 1),
            best_practices=round((cats.get("best-practices", {}).get("score") or 0) * 100, 1),
        )
    except subprocess.TimeoutExpired:
        print(f"[evaluator] Lighthouse timed out for {url}")
        return None
    except (json.JSONDecodeError, KeyError) as e:
        print(f"[evaluator] Failed to parse Lighthouse output: {e}")
        return None
    finally:
        Path(output_path).unlink(missing_ok=True)


def take_screenshot(url: str) -> Optional[bytes]:
    """
    Capture a screenshot using firecrawl-cli.
    firecrawl-cli outputs a URL to a cloud-hosted screenshot — we download it.
    Returns PNG bytes or None.
    """
    import re
    import httpx

    print(f"[evaluator] Taking screenshot of {url}...")
    try:
        npx = _npx()
    except FileNotFoundError as e:
        print(f"[evaluator] {e}")
        return None

    env = {**os.environ.copy(), "FIRECRAWL_API_KEY": settings.FIRECRAWL_API_KEY}

    try:
        result = subprocess.run(
            [npx, "firecrawl-cli", "scrape", url, "--format", "screenshot"],
            capture_output=True,
            text=True,
            timeout=SCREENSHOT_TIMEOUT,
            env=env,
        )
    except subprocess.TimeoutExpired:
        print(f"[evaluator] Screenshot timed out for {url}")
        return None

    # Parse screenshot URL from output: "Screenshot: https://..."
    match = re.search(r'Screenshot:\s*(https?://\S+)', result.stdout)
    if not match:
        print(f"[evaluator] No screenshot URL in firecrawl output")
        return None

    screenshot_url = match.group(1).strip()
    try:
        resp = httpx.get(screenshot_url, timeout=30, follow_redirects=True)
        resp.raise_for_status()
        return resp.content
    except Exception as e:
        print(f"[evaluator] Failed to download screenshot: {e}")
        return None


def analyze_screenshot_with_claude(screenshot_bytes: bytes) -> ScreenshotAnalysis:
    """Send screenshot to Claude Vision for design quality analysis."""
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    # Detect image format
    if screenshot_bytes[:8] == b'\x89PNG\r\n\x1a\n':
        media_type = "image/png"
    else:
        media_type = "image/jpeg"

    image_b64 = base64.standard_b64encode(screenshot_bytes).decode()

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {"type": "base64", "media_type": media_type, "data": image_b64},
                },
                {
                    "type": "text",
                    "text": (
                        "Evaluate this website screenshot for design quality.\n"
                        "Score it 0-100 (100 = excellent modern design, 0 = completely broken).\n"
                        "Return ONLY valid JSON:\n"
                        '{"visual_score": <int>, "issues": [<specific problems>], "mobile_responsive": <bool>}\n\n'
                        "Check for: outdated aesthetics (pre-2015), broken layout, poor typography, "
                        "low contrast, no clear CTA, cluttered navigation, non-mobile-friendly spacing."
                    ),
                },
            ],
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
        return ScreenshotAnalysis(
            visual_score=float(parsed.get("visual_score", 50)),
            issues=parsed.get("issues", []),
            mobile_responsive=bool(parsed.get("mobile_responsive", True)),
        )
    except (json.JSONDecodeError, KeyError):
        return ScreenshotAnalysis(visual_score=50, issues=["Could not analyze screenshot"], mobile_responsive=True)


def evaluate_company(company_id: int) -> WebsiteEvaluation:
    """Full evaluation: Lighthouse + screenshot + Claude Vision → is_bad verdict."""
    company = db.get_company(company_id)
    if not company:
        raise ValueError(f"Company {company_id} not found")

    print(f"[evaluator] Evaluating {company.name} ({company.website_url})")
    evaluation = WebsiteEvaluation(company_id=company_id)

    # Step 1: Lighthouse
    lh = run_lighthouse(company.website_url)
    if lh:
        evaluation.lighthouse_performance = lh.performance
        evaluation.lighthouse_accessibility = lh.accessibility
        evaluation.lighthouse_seo = lh.seo
        evaluation.lighthouse_best_practices = lh.best_practices
        evaluation.lighthouse_combined = lh.combined
        print(
            f"[evaluator] Lighthouse: perf={lh.performance:.0f} a11y={lh.accessibility:.0f} "
            f"seo={lh.seo:.0f} bp={lh.best_practices:.0f} combined={lh.combined:.1f}"
        )
    else:
        print("[evaluator] Lighthouse failed — skipping score")

    # Step 2: Screenshot + Claude Vision (only if Anthropic key configured)
    if settings.ANTHROPIC_API_KEY and settings.FIRECRAWL_API_KEY:
        screenshot = take_screenshot(company.website_url)
        if screenshot:
            analysis = analyze_screenshot_with_claude(screenshot)
            evaluation.visual_score = analysis.visual_score
            evaluation.visual_issues = analysis.issues
            evaluation.mobile_responsive = analysis.mobile_responsive
            print(
                f"[evaluator] Visual: score={analysis.visual_score:.0f} "
                f"mobile={analysis.mobile_responsive} issues={analysis.issues}"
            )
    else:
        print("[evaluator] Skipping visual analysis (no API keys)")

    # Step 3: Verdict
    evaluation.is_bad = evaluation.compute_is_bad(THRESHOLDS)
    db.save_evaluation(evaluation)

    new_status = CompanyStatus.EVALUATED if evaluation.is_bad else CompanyStatus.SKIPPED
    db.update_company_status(company_id, new_status)

    verdict = "BAD (will process)" if evaluation.is_bad else "GOOD (skipping)"
    print(f"[evaluator] Verdict: {verdict}")
    return evaluation


def run_evaluation(company_id: int) -> None:
    evaluate_company(company_id)
