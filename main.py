#!/usr/bin/env python3
"""
Lead-to-Website Pipeline — CLI entry point.

Usage:
  python main.py import leads.csv [--profile linkedin]
  python main.py evaluate --company-id 1
  python main.py scrape --company-id 1
  python main.py generate --company-id 1
  python main.py build --company-id 1
  python main.py deploy --company-id 1
  python main.py outreach --limit 10
  python main.py run
  python main.py status
"""

import argparse
import asyncio
import sys

import db


def cmd_import(args) -> None:
    from pipeline.discovery import run_import
    run_import(csv_path=args.csv_file, profile=args.profile)


def cmd_evaluate(args) -> None:
    from pipeline.evaluator import run_evaluation
    run_evaluation(company_id=args.company_id)


def cmd_scrape(args) -> None:
    from pipeline.scraper import run_scrape
    run_scrape(company_id=args.company_id)


def cmd_generate(args) -> None:
    from pipeline.generator import run_generate
    run_generate(company_id=args.company_id, prompt_name=getattr(args, "prompt", None))


def cmd_build(args) -> None:
    from pipeline.builder import run_build
    run_build(company_id=args.company_id)


def cmd_deploy(args) -> None:
    from pipeline.deployer import run_deploy
    asyncio.run(run_deploy(company_id=args.company_id))


def cmd_outreach(args) -> None:
    from pipeline.outreach import export_sendr_csv
    path = export_sendr_csv(limit=args.limit, all_deployed=getattr(args, "all", False))
    print(f"[outreach] CSV saved to: {path}")


def cmd_run(args) -> None:
    """Process all imported companies through the pipeline (evaluate → scrape → generate → build → deploy → outreach)."""
    from models.company import CompanyStatus
    from pipeline.builder import run_build
    from pipeline.deployer import run_deploy
    from pipeline.evaluator import run_evaluation
    from pipeline.generator import run_generate
    from pipeline.outreach import run_outreach
    from pipeline.scraper import run_scrape

    # Pick up all companies that haven't been deployed yet
    processable = [CompanyStatus.DISCOVERED, CompanyStatus.EVALUATED,
                   CompanyStatus.SCRAPED, CompanyStatus.GENERATED]
    companies = []
    for status in processable:
        companies.extend(db.get_companies_by_status(status, limit=100))
    print(f"[run] {len(companies)} companies to process")

    for company in companies:
        print(f"\n[run] Processing {company.name} (id={company.id}, status={company.status})")
        try:
            # Step 1: Evaluate (Lighthouse + visual score)
            if company.status == "discovered":
                run_evaluation(company_id=company.id)
                # Refresh status — evaluate may set to SKIPPED if website is good
                company = db.get_company(company.id)
                if company.status == "skipped":
                    print(f"[run] {company.name} has a good website — skipping")
                    continue

            # Step 2: Scrape
            if company.status in ("discovered", "evaluated"):
                run_scrape(company_id=company.id)

            # Step 3: Generate (AI)
            if company.status in ("discovered", "evaluated", "scraped"):
                run_generate(company_id=company.id)

            # Step 4: Build + Deploy
            if company.status in ("discovered", "evaluated", "scraped", "generated"):
                run_build(company_id=company.id)
                asyncio.run(run_deploy(company_id=company.id))
        except Exception as e:
            print(f"[run] Error processing company {company.id}: {e}")
            continue

    run_outreach(limit=100)
    print("\n[run] Pipeline complete")


def cmd_status(args) -> None:
    from models.company import CompanyStatus
    print("\n=== Pipeline Status ===")
    for status in CompanyStatus:
        companies = db.get_companies_by_status(status, limit=1000)
        if companies:
            print(f"  {status.value:12} : {len(companies)}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Lead-to-Website Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # import
    p = subparsers.add_parser("import", help="Import leads from a CSV file")
    p.add_argument("csv_file", type=str, help="Path to CSV file")
    p.add_argument("--profile", type=str, default=None, help="Column profile: linkedin, apollo, generic, or auto-detect")

    # evaluate
    p = subparsers.add_parser("evaluate", help="Evaluate a company's website quality")
    p.add_argument("--company-id", type=int, required=True)

    # scrape
    p = subparsers.add_parser("scrape", help="Scrape content from a company's website")
    p.add_argument("--company-id", type=int, required=True)

    # generate
    p = subparsers.add_parser("generate", help="Generate AI-powered React site")
    p.add_argument("--company-id", type=int, required=True)
    p.add_argument("--prompt", type=str, default=None, help="Design prompt name (e.g., evr-dark)")

    # build
    p = subparsers.add_parser("build", help="Build generated site with Vite")
    p.add_argument("--company-id", type=int, required=True)

    # deploy
    p = subparsers.add_parser("deploy", help="Deploy built site to Vercel")
    p.add_argument("--company-id", type=int, required=True)

    # outreach
    p = subparsers.add_parser("outreach", help="Export Sendr CSV for deployed companies")
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--all", action="store_true", help="Re-export all deployed companies (overwrites CSV)")

    # run
    p = subparsers.add_parser("run", help="Process imported leads through the full pipeline")

    # status
    subparsers.add_parser("status", help="Show pipeline status counts")

    args = parser.parse_args()

    # Initialize DB on every invocation
    db.init_db()

    dispatch = {
        "import": cmd_import,
        "evaluate": cmd_evaluate,
        "scrape": cmd_scrape,
        "generate": cmd_generate,
        "build": cmd_build,
        "deploy": cmd_deploy,
        "outreach": cmd_outreach,
        "run": cmd_run,
        "status": cmd_status,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
