import psycopg2

DB_URL = "postgresql://postgres:1bzrS10tqM5UiTTf@db.qtccfjleseiqtreerarp.supabase.co:5432/postgres"


def persist_jobs(jobs: list) -> None:
    rows = [
        (
            job.title,
            job.description,
            job.salary_min,
            job.location or "Remote",
            job.source,
            job.source_url,
            str(job.id),
        )
        for job in jobs
        if job.title and job.description and job.source_url and job.source
    ]

    skipped = len(jobs) - len(rows)
    if skipped:
        print(f"[WARN] Skipped {skipped} jobs with missing required fields")

    if not rows:
        print("No valid rows to insert")
        return

    conn = psycopg2.connect(DB_URL)
    try:
        with conn.cursor() as cursor:
            cursor.executemany(
                """
                INSERT INTO "JobPosting" (job_title, job_description, salary, location, source, source_url, source_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (source_url) DO NOTHING
                """,
                rows,
            )
        conn.commit()
        print(f"Persisted up to {len(rows)} rows to JobPosting (duplicates silently skipped)")
    except Exception as e:
        conn.rollback()
        raise
    finally:
        conn.close()
