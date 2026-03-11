

# Greenhouse API — Job Posts

## Overview

Job posts represent the public-facing listings for a job (as seen on the job board). A single job can have multiple job posts. Authentication is via Basic Auth header on all requests.

---

## Endpoints

### List all job posts
```
GET https://harvest.greenhouse.io/v1/job_posts
```

### Get a single job post
```
GET https://harvest.greenhouse.io/v1/job_posts/{id}
```

### List all job posts for a specific job
```
GET https://harvest.greenhouse.io/v1/jobs/{id}/job_posts
```

### Get a single job post for a specific job (legacy — prefer the list endpoint above)
```
GET https://harvest.greenhouse.io/v1/jobs/{id}/job_post
```

---

## Query Parameters

| Parameter | Applies To | Description |
|---|---|---|
| `per_page` | List endpoints | Integer 1–500, defaults to 100 |
| `page` | List endpoints | Pagination cursor |
| `skip_count` | List all | Improves performance; removes `last` from link header |
| `created_before` | List all | ISO-8601 timestamp |
| `created_after` | List all | ISO-8601 timestamp |
| `updated_before` | List all | ISO-8601 timestamp |
| `updated_after` | List all | ISO-8601 timestamp |
| `live` | List all | If true, return only live posts |
| `active` | List all, List for job | true = active only, false = deleted only, omit = both |
| `internal` | List all | true = internal only, false = external only, omit = both |
| `full_content` | All | If true, returns full content including board intro, pay ranges, conclusion |

---

## Job Post Object

| Field | Type | Description |
|---|---|---|
| `id` | int | Job post ID |
| `title` | string | Job post title |
| `job_id` | int or null | ID of the parent job. Null indicates a prospect post |
| `active` | bool | False if this post has been deleted |
| `live` | bool | True if post status is live |
| `internal` | bool | True if posted to internal job board |
| `external` | bool | True if posted to external job board |
| `first_published_at` | ISO-8601 | When the post was first set to live |
| `created_at` | ISO-8601 | Creation timestamp |
| `updated_at` | ISO-8601 | Last updated timestamp |
| `content` | string (HTML) | Job description shown on external board |
| `internal_content` | string (HTML) | Job description for internal board (if different) |
| `demographic_question_set_id` | int | Associated demographic question set |
| `location.name` | string | Location display string |
| `questions` | array | Application form questions (see below) |

---

## Questions Array

Each item in `questions` represents a form field on the job application.

| Field | Type | Description |
|---|---|---|
| `label` | string | Display label shown to applicant |
| `name` | string | POST parameter name used when submitting via Job Board API |
| `type` | string | Field type (see types below) |
| `required` | bool | Whether the field is required |
| `private` | bool | If true, answer is not visible to applicants |
| `values` | array | Options for select/boolean fields. Empty array for text fields |
| `description` | string (HTML) or null | Helper text shown below the field |

### Question types

| Type | Description |
|---|---|
| `short_text` | Single-line text input |
| `attachment` | File upload (used for resume, cover letter) |
| `boolean` | Yes/No, values are `{value: 0, label: "No"}` and `{value: 1, label: "Yes"}` |
| `multi_select` | Multiple choice, values array contains `{value: int, label: string}` options |

### Standard vs custom question names

- **Standard fields** have consistent names across all job posts: `first_name`, `last_name`, `email`, `phone`, `resume`, `cover_letter`
- **Custom questions** are prefixed with `question_`: e.g. `question_234567`, `question_345678[]`
- Array-style custom questions use `[]` suffix: `question_345678[]`

---

## Usage Notes for Aggregation

- Use `live=true` and `active=true` to fetch only currently open positions
- Use `updated_after` with a recent timestamp to poll for new/changed posts efficiently
- `content` field contains the full job description as HTML — strip tags before passing to Claude
- The `questions` array is essential for Part 3 (form submission) — store it alongside each job