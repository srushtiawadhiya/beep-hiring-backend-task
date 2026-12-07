"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from datetime import date, datetime

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize whitespace, casing, and known city aliases."""
    if city is None:
        return ""
    cleaned = " ".join(str(city).strip().split())
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove repeated posts using case-insensitive company + title + city."""
    seen, out = set(), []
    for job in jobs:
        key = (
            str(job.get("company", "")).strip().casefold(),
            str(job.get("title", "")).strip().casefold(),
            normalize_city(job.get("city", "")).casefold(),
        )
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def fresher_feed(jobs):
    return [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def _posted_sort_key(job):
    """Return a sortable date; missing or malformed dates sort last."""
    value = job.get("posted_on") or job.get("posted_at") or ""
    try:
        if isinstance(value, (int, float)):
            return (1, float(value))
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return (1, parsed.timestamp())
    except (TypeError, ValueError, OverflowError):
        try:
            return (1, date.fromisoformat(str(value)).toordinal())
        except (TypeError, ValueError):
            return (0, 0)


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role, optionally keeping fresher-friendly posts.

    Results are newest first. The input collection is not modified.
    """
    candidates = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
    ]

    if city and str(city).strip():
        wanted_city = normalize_city(city).casefold()
        candidates = [
            job for job in candidates
            if normalize_city(job.get("city", "")).casefold() == wanted_city
        ]

    if role_contains and str(role_contains).strip():
        query = str(role_contains).strip().casefold()
        candidates = [
            job for job in candidates
            if query in str(job.get("title", "")).casefold()
        ]

    return sorted(candidates, key=_posted_sort_key, reverse=True)
