"""
Vite build runner.

Runs `npm run build` (vite build) inside a prepared site directory and returns the dist/ path.
"""

import subprocess
from pathlib import Path

import db
from config import settings


class BuildError(Exception):
    pass


def ensure_deps_installed() -> None:
    """
    Ensure npm dependencies are installed in the scaffold directory.
    Output sites symlink node_modules from here.
    """
    scaffold_dir = settings.SCAFFOLD_DIR
    node_modules = scaffold_dir / "node_modules"

    if node_modules.exists():
        return

    print(f"[builder] Installing dependencies in scaffold...")
    result = subprocess.run(
        ["npm", "install"],
        cwd=str(scaffold_dir),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise BuildError(f"npm install failed in scaffold:\n{result.stderr}")
    print(f"[builder] Dependencies installed")


def build_site(site_dir: Path) -> Path:
    """
    Run `vite build` in site_dir. Returns the dist/ path on success.
    """
    if not site_dir.exists():
        raise FileNotFoundError(f"Site directory not found: {site_dir}")

    print(f"[builder] Building site at {site_dir}...")
    result = subprocess.run(
        ["npm", "run", "build"],
        cwd=str(site_dir),
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise BuildError(f"vite build failed:\n{result.stdout}\n{result.stderr}")

    dist_path = site_dir / "dist"
    if not dist_path.exists():
        raise BuildError(f"Build succeeded but dist/ not found at {dist_path}")

    file_count = sum(1 for _ in dist_path.rglob("*") if _.is_file())
    print(f"[builder] Build complete: {file_count} files in {dist_path}")
    return dist_path


def build_company_site(company_id: int) -> Path:
    """Full build flow for a company: ensure deps, build."""
    site = db.get_generated_site(company_id)
    if not site:
        raise ValueError(f"No generated site record for company {company_id}")

    site_dir = Path(site.output_path)
    ensure_deps_installed()
    return build_site(site_dir)


def run_build(company_id: int) -> None:
    dist_path = build_company_site(company_id)
    print(f"[builder] Dist ready at: {dist_path}")
