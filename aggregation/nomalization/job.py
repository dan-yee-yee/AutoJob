from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Job():
    # Identity
    id: str                          # your internal UUID
    source: str
    source_id: str                   # original ID from the source
    source_url: str                  # canonical apply URL

    # Core fields
    title: str
    company: str
    description: str                 # plain text, HTML stripped

    # Location
    location: Optional[str]          # normalized to "City, State" or "Remote"
    remote: Optional[bool]

    # Seniority
    experience_min_years: Optional[int]
    experience_max_years: Optional[int]

    # Compensation
    salary_min: Optional[int]        # always stored in USD/year
    salary_max: Optional[int]

    # Timestamps
    posted_at: Optional[datetime]    # when the company posted it
    collected_at: datetime           # when your system found it

    # Classification
    relevance_score: Optional[int]   # 1-10 from LLM
    relevance_reason: Optional[str]
    tags: list                       # ["python", "react", "fintech"]

    # Always keep the original
    raw: dict

    # Status tracking (for parts 2 and 3 later)
    status: str = "new"              # new, tailoring, applied, rejected
