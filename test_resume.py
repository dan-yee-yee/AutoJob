import json
import uuid
from datetime import datetime

from aggregation.nomalization.job import Job
from resume.main import generate_resume

test_job = Job(
    id=str(uuid.uuid4()),
    source="greenhouse",
    source_id="test-123",
    source_url="https://boards.greenhouse.io/test/jobs/123",
    title="Software Engineer",
    company="stripe",
    description="We are looking for a software engineer with experience in Python, distributed systems, and API design. You will build scalable backend services and work closely with product teams.",
    location="Remote",
    remote=True,
    experience_min_years=None,
    experience_max_years=None,
    salary_min=None,
    salary_max=None,
    posted_at=None,
    collected_at=datetime.utcnow(),
    relevance_score=None,
    relevance_reason=None,
    tags=[],
    status="new",
    raw={}
)

path = generate_resume(test_job)
print(f"Output: {path}")
