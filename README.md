# Job Feed API

A small Python job feed built from 325 fictional job posts.

## Setup

Requires Python 3.9+; no third-party packages are needed.

```bash
python -m pytest -q
python app.py
```

The API listens on port `5000` by default. Hosts such as Render can provide
a `PORT` environment variable, which the server reads automatically.

## Endpoint

```http
GET /jobs?city=Pune&q=analyst
```

- `city` is optional and is matched case-insensitively (known aliases are normalized).
- `q` is an optional case-insensitive substring search against the job title.
- Fresher-only results are returned by default.
- Pass `fresher_only=false` to include all experience levels.

Example:

```bash
curl "http://localhost:5000/jobs?city=Pune&q=analyst"
```

Results are JSON and sorted newest first by `posted_on`.
