"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from typing import TypedDict

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

class Job(TypedDict):
    id: str
    title: str
    company: str
    city: str
    experience: str
    posted_on: str  # YYYY-MM-DD, so text order is date order
    url: str

def load(path: str = "data/jobs.json") -> list[Job]:
    with open(path, encoding="utf-8") as f:
        jobs: list[Job] = json.load(f)
    return jobs

def normalize_city(city: str) -> str:
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience: str) -> float | None:
    """Smallest number of years a post accepts. Without a number, 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    # "1 year 6 months" is one amount, not a range.
    e = re.sub(r"(\d+)\s*(?:years?|yrs?)\s*(?:and\s*)?(\d+)\s*months?",
               lambda m: f"{int(m[1]) + int(m[2]) / 12} years", e)
    # At most 2 digits before the point, so batch years like 2026 are not read as experience.
    found = re.findall(r"(?<!\d)(?<!\d\.)(\d{1,2}(?:\.\d+)?)(?!\d)\s*\+?\s*(months?|years?|yrs?)?", e)
    years, in_months = [], False
    for num, unit in reversed(found):  # right to left, so "6-12 months" applies the unit to both
        if unit:
            in_months = unit.startswith("m")
        years.append(float(num) / 12 if in_months else float(num))
    if years:
        return min(years)
    return 0 if "fresher" in e or "intern" in e else None

def is_fresher(job: Job) -> bool:
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs: list[Job]) -> list[Job]:
    """Remove the same post listed twice (same company + title + city, ignoring case).
    Keeps the latest posted_on and returns newest first."""
    seen: set[tuple[str, str, str]] = set()
    out: list[Job] = []
    for j in sorted(jobs, key=_posted_on, reverse=True):
        k = (j["company"].strip().casefold(), j["title"].strip().casefold(), normalize_city(j["city"]))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs: list[Job]) -> list[Job]:
    # Filter before dedupe, else a senior post can knock out a fresher post with the same key.
    return _clean([j for j in jobs if is_fresher(j)])

def search(jobs: list[Job], city: str | None = None, role_contains: str | None = None,
           fresher_only: bool = True) -> list[Job]:
    """Matching posts, newest first. A blank city or role_contains means no filter."""
    for name, value in (("city", city), ("role_contains", role_contains)):
        if value is not None and not isinstance(value, str):
            raise TypeError(f"{name} must be a string or None")
    if not isinstance(fresher_only, bool):
        raise TypeError("fresher_only must be a bool")

    results = fresher_feed(jobs)
    if not fresher_only:
        # Deduped separately, so every fresher result stays in the full list.
        others = _clean([j for j in jobs if not is_fresher(j)])
        results = sorted(results + others, key=_posted_on, reverse=True)
    if city and city.strip():
        wanted_city = normalize_city(city).casefold()
        results = [j for j in results if j["city"].casefold() == wanted_city]
    if role_contains and role_contains.strip():
        wanted_role = role_contains.strip().casefold()
        results = [j for j in results if wanted_role in j["title"].casefold()]
    return results

def _posted_on(job: Job) -> str:
    return job.get("posted_on", "")

def _clean(jobs: list[Job]) -> list[Job]:
    return [Job(**{**j, "city": normalize_city(j["city"])}) for j in dedupe(jobs)]
