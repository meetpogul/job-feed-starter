"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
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

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case).
    Keeps the latest posted_on and returns newest first."""
    seen, out = set(), []
    for j in sorted(jobs, key=lambda j: j.get("posted_on", ""), reverse=True):
        k = (j["company"].strip().casefold(), j["title"].strip().casefold(), normalize_city(j["city"]))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    # Filter before dedupe, else a senior post can knock out a fresher post with the same key.
    freshers = [j for j in jobs if is_fresher(j)]
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(freshers)]
