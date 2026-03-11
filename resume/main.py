import json
import os
import re
from types import SimpleNamespace

from google import genai
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML

from aggregation.nomalization.job import Job

CANDIDATE = {
    "name": "Daniel Sappington",
    "contact": {
        "phone": "425-583-6384",
        "email": "danielmsappington@gmail.com",
        "linkedin": "linkedin.com/in/daniel-sappington",
        "github": "github.com/dan-yee-yee"
    },
    "education": [{
        "degree": "Bachelor of Science in Computer Science",
        "school": "Rochester Institute of Technology",
        "date": "Aug 2022 – May 2026"
    }]
}


def apply_bold(text: str, bold_terms: list) -> str:
    if not bold_terms:
        return text
    for term in sorted(bold_terms, key=len, reverse=True):
        escaped = re.escape(term)
        text = re.sub(f'({escaped})', r'<strong>\1</strong>', text, flags=re.IGNORECASE)
    return text


def _validate_resume_json(data: dict) -> None:
    if "skills" not in data:
        raise ValueError("Missing 'skills' field")
    skills = data["skills"]
    for category in ("programming_languages", "frameworks_and_tools", "software_engineering", "professional"):
        if category not in skills:
            raise ValueError(f"Missing skills category: {category}")
        cat = skills[category]
        if not isinstance(cat.get("values"), list):
            raise ValueError(f"skills.{category}.values must be a list")
        if not isinstance(cat.get("bold"), list):
            raise ValueError(f"skills.{category}.bold must be a list")

    if not isinstance(data.get("work_experience"), list):
        raise ValueError("'work_experience' must be a list")
    for i, exp in enumerate(data["work_experience"]):
        for field in ("role", "company"):
            if not isinstance(exp.get(field), str):
                raise ValueError(f"work_experience[{i}].{field} must be a str")
        for field in ("stack", "bullets"):
            if not isinstance(exp.get(field), list):
                raise ValueError(f"work_experience[{i}].{field} must be a list")
        for j, bullet in enumerate(exp["bullets"]):
            if not isinstance(bullet.get("text"), str):
                raise ValueError(f"work_experience[{i}].bullets[{j}].text must be a str")
            if not isinstance(bullet.get("bold"), list):
                raise ValueError(f"work_experience[{i}].bullets[{j}].bold must be a list")
            if not isinstance(bullet.get("reasoning"), str):
                raise ValueError(f"work_experience[{i}].bullets[{j}].reasoning must be a str")

    if not isinstance(data.get("projects"), list):
        raise ValueError("'projects' must be a list")
    for i, proj in enumerate(data["projects"]):
        if not isinstance(proj.get("name"), str):
            raise ValueError(f"projects[{i}].name must be a str")
        if not isinstance(proj.get("stack"), list):
            raise ValueError(f"projects[{i}].stack must be a list")
        if not isinstance(proj.get("bullets"), list):
            raise ValueError(f"projects[{i}].bullets must be a list")
        for j, bullet in enumerate(proj["bullets"]):
            if not isinstance(bullet.get("text"), str):
                raise ValueError(f"projects[{i}].bullets[{j}].text must be a str")
            if not isinstance(bullet.get("bold"), list):
                raise ValueError(f"projects[{i}].bullets[{j}].bold must be a list")


def generate_resume(job: Job) -> str:
    """
    Takes a normalized Job object, generates a tailored resume PDF,
    saves it to submit/, and returns the path to the saved PDF.
    """
    # Step 1: Build prompt and call Gemini
    with open("resume/prompt.md", "r") as f:
        prompt_template = f.read()
    with open("resume/base_resume.md", "r") as f:
        base_resume = f.read()

    description_truncated = job.description[:6000]
    job_description_text = f"Job Title: {job.title}\n\n{description_truncated}"
    prompt = (prompt_template
              .replace("{base_resume_framework}", base_resume)
              .replace("{job_description}", job_description_text))

    client = genai.Client(api_key="AIzaSyDZeNSTCCOHHrlYHnjdib4p6BSaCyWPmyo")
    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt,
    )
    raw_text = response.text

    # Step 2: Parse and validate JSON response
    clean = re.sub(r'^```[a-z]*\n?', '', raw_text.strip(), flags=re.MULTILINE)
    clean = re.sub(r'```$', '', clean.strip())
    resume_json = json.loads(clean)

    try:
        _validate_resume_json(resume_json)
    except ValueError as e:
        print(f"[resume] JSON validation error: {e}")
        raise

    # Strip any markdown bold/italic markers Gemini may have put in bullet text
    for exp in resume_json["work_experience"]:
        for bullet in exp["bullets"]:
            bullet["text"] = re.sub(r'\*+|_', '', bullet["text"])
    for proj in resume_json["projects"]:
        for bullet in proj["bullets"]:
            bullet["text"] = re.sub(r'\*+|_', '', bullet["text"])

    # Step 3: Render HTML via Jinja2
    env = Environment(loader=FileSystemLoader('resume'))
    env.filters['apply_bold'] = apply_bold
    template = env.get_template('template.html')
    skills_ns = {
        cat: SimpleNamespace(**cat_data)
        for cat, cat_data in resume_json["skills"].items()
    }
    render_data = {**CANDIDATE, **resume_json, "skills": skills_ns}
    html_output = template.render(**render_data)

    # Step 4: Convert to PDF via WeasyPrint and save to submit/
    os.makedirs("submit", exist_ok=True)
    company_slug = job.company.lower().replace(" ", "-")
    pdf_path = f"submit/{company_slug}-{job.title}-danielsappington-resume.pdf"
    HTML(string=html_output).write_pdf(pdf_path)

    print(f"[resume] PDF saved → {pdf_path}")
    return pdf_path
