import uuid
import json
import re
import html
import requests
import sys
from datetime import datetime, timezone, timedelta
from dataclasses import asdict
from pathlib import Path
from aggregation.storage.db import persist_jobs

sys.path.insert(0, str(Path(__file__).parent.parent))
from nomalization.job import Job

COMPANIES_FILE = Path(__file__).parent / "greenhouse_companies.txt"
STORAGE_DIR = Path(__file__).parent.parent / "storage"
API_BASE = "https://boards-api.greenhouse.io/v1/boards/{company}/jobs"


def strip_html(text):
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r'<[^>]+>', ' ', text)
    return ' '.join(text.split())


def normalize_job(job: dict, company_slug: str) -> Job:
    return Job(
        id=str(uuid.uuid4()),
        source="greenhouse",
        source_id=str(job["id"]),
        source_url=job["absolute_url"],
        title=job["title"],
        company=company_slug,
        description=strip_html(job.get("content", "")),
        location=None,
        remote=None,
        experience_min_years=None,
        experience_max_years=None,
        salary_min=None,
        salary_max=None,
        posted_at=None,
        collected_at=datetime.now(timezone.utc),
        relevance_score=None,
        relevance_reason=None,
        tags=[],
        raw=job,
    )


def serialize_job(j: Job) -> dict:
    d = asdict(j)
    d["collected_at"] = j.collected_at.isoformat()
    if j.posted_at is not None:
        d["posted_at"] = j.posted_at.isoformat()
    return d


def collect_jobs(job_queue=None):
    slugs = [
        line.strip().lower()
        for line in COMPANIES_FILE.read_text().splitlines()
        if line.strip()
    ]

    cutoff = datetime.now(timezone.utc) - timedelta(hours=1)
    all_jobs = []

    for slug in slugs:
        try:
            resp = requests.get(API_BASE.format(company=slug), timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            print(f"[WARN] {slug}: {e}")
            continue

        for job in data.get("jobs", []):
            updated_raw = job.get("updated_at", "")
            try:
                updated_at = datetime.fromisoformat(updated_raw)
                if updated_at.tzinfo is None:
                    updated_at = updated_at.replace(tzinfo=timezone.utc)
            except Exception:
                continue

            # if updated_at >= cutoff:
            try:
                detail_resp = requests.get(
                    API_BASE.format(company=slug) + f"/{job['id']}",
                    timeout=10,
                )
                detail_resp.raise_for_status()
                job_detail = detail_resp.json()
            except Exception as e:
                print(f"[WARN] {slug}/{job['id']}: {e}")
                continue

            # all_jobs.append(normalize_job(job_detail, slug))
            normalized_job = normalize_job(job_detail, slug)

            if job_queue is not None:
                job_queue.put(normalized_job)

            all_jobs.append(normalized_job)
            print('appended jobs!')

    # STORAGE_DIR.mkdir(exist_ok=True)
    # timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    # out_path = STORAGE_DIR / f"jobs_{timestamp}.json"
    # out_path.write_text(json.dumps([serialize_job(j) for j in all_jobs], indent=2))
    # print(f"Wrote {len(all_jobs)} jobs to {out_path}")

    
    print('persisting....')
    persist_jobs(all_jobs)

    return all_jobs
