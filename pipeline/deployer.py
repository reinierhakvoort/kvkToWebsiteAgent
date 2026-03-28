"""
Vercel deployment via REST API.

Flow:
1. Collect all files from dist/, compute SHA1 per file
2. POST /v13/deployments with file metadata
3. Upload any missing files via POST /v2/files
4. Re-POST deployment → get live URL
"""

import base64
import hashlib
import mimetypes
from pathlib import Path

import httpx

import db
from config import settings
from models.company import CompanyStatus

VERCEL_API_BASE = "https://api.vercel.com"


def _collect_files(dist_path: Path) -> list[dict]:
    """Collect all files from dist/, return list with path, sha1, size, data_b64."""
    files = []
    for file_path in dist_path.rglob("*"):
        if not file_path.is_file():
            continue
        relative = file_path.relative_to(dist_path)
        content = file_path.read_bytes()
        sha1 = hashlib.sha1(content).hexdigest()
        files.append({
            "file": str(relative).replace("\\", "/"),
            "sha": sha1,
            "size": len(content),
            "data_b64": base64.b64encode(content).decode(),
        })
    return files


async def _upload_file(client: httpx.AsyncClient, headers: dict, file_info: dict) -> None:
    content_type = mimetypes.guess_type(file_info["file"])[0] or "application/octet-stream"
    upload_headers = {
        **headers,
        "Content-Type": content_type,
        "x-vercel-digest": file_info["sha"],
        "Content-Length": str(file_info["size"]),
    }
    data = base64.b64decode(file_info["data_b64"])
    params = {"teamId": settings.VERCEL_TEAM_ID} if settings.VERCEL_TEAM_ID else {}
    resp = await client.post(f"{VERCEL_API_BASE}/v2/files", headers=upload_headers, content=data, params=params)
    resp.raise_for_status()


async def _post_deployment(
    client: httpx.AsyncClient,
    headers: dict,
    files: list[dict],
    project_name: str,
) -> dict:
    payload = {
        "name": project_name,
        "files": [{"file": f["file"], "sha": f["sha"], "size": f["size"]} for f in files],
        "projectSettings": {"framework": None},
        "target": "production",
    }
    params = {}
    if settings.VERCEL_TEAM_ID:
        params["teamId"] = settings.VERCEL_TEAM_ID

    resp = await client.post(
        f"{VERCEL_API_BASE}/v13/deployments",
        headers=headers,
        json=payload,
        params=params,
    )

    if resp.status_code == 400:
        error = resp.json()
        if error.get("error", {}).get("code") == "missing_files":
            return error  # caller will upload missing files and retry
    resp.raise_for_status()
    return resp.json()


async def deploy_to_vercel(company_id: int) -> str:
    """Deploy the built dist/ for a company to Vercel. Returns the live URL."""
    if not settings.VERCEL_TOKEN:
        raise ValueError("VERCEL_TOKEN not configured in .env")

    company = db.get_company(company_id)
    if not company:
        raise ValueError(f"Company {company_id} not found")

    site = db.get_generated_site(company_id)
    if not site:
        raise ValueError(f"No generated site record for company {company_id}")

    dist_path = Path(site.output_path) / "dist"
    if not dist_path.exists():
        raise FileNotFoundError(f"dist/ not found at {dist_path} — run build first")

    project_name = f"site-{company.slug}"
    headers = {
        "Authorization": f"Bearer {settings.VERCEL_TOKEN}",
        "Content-Type": "application/json",
    }

    print(f"[deployer] Collecting files from {dist_path}...")
    files = _collect_files(dist_path)
    print(f"[deployer] {len(files)} files to deploy for project '{project_name}'")

    async with httpx.AsyncClient(timeout=120.0) as client:
        deployment = await _post_deployment(client, headers, files, project_name)

        # Upload any missing files
        missing_shas = set()
        if "error" in deployment and deployment["error"].get("code") == "missing_files":
            missing_shas = set(deployment["error"].get("missing", []))

        if missing_shas:
            print(f"[deployer] Uploading {len(missing_shas)} missing files...")
            missing_files = [f for f in files if f["sha"] in missing_shas]
            for file_info in missing_files:
                await _upload_file(client, headers, file_info)
            deployment = await _post_deployment(client, headers, files, project_name)

    deployment_id = deployment.get("id", "")
    url = f"https://{deployment.get('url', f'{project_name}.vercel.app')}"

    db.update_site_vercel_url(company_id, url, deployment_id)
    db.update_company_status(company_id, CompanyStatus.DEPLOYED)
    print(f"[deployer] Deployed! Live URL: {url}")
    return url


async def run_deploy(company_id: int) -> None:
    url = await deploy_to_vercel(company_id)
    print(f"[deployer] {url}")
