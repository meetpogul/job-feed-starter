# MEMORY

## 2026-12-07: Should `fresher_feed` dedupe before or after filtering?

**Question:** Freshers were still missing after the three test-covered bugs were understood.

**Evidence (data/jobs.json, 325 posts, 224 of them fresher):** posts sharing company + title + city
often differ in experience (e.g. J065 "5+ years" and J110 "Fresher"). Dedupe-then-filter gave 164
posts; filter-then-dedupe gave 176. The 12 lost openings existed only as fresher posts hidden behind
an earlier senior one.

**Decision:** filter first, then dedupe. `dedupe` keeps the latest `posted_on` (this swapped 14 of
the 176 entries for a newer copy).

## 2026-12-07: How is experience text judged?

**Question:** Text-first matching read "5+ years international sales" as 0, and digits-only parsing
read "6 months" as 6 years and "1.5-3 years" as a fresher post.

**Decision (owner):** numbers first, "fresher"/"intern" only when there is no number. Do not filter by
title (17 "Senior Software Engineer" posts ask for fresher-level experience). Do not make `load()`
path-independent; the build runs from the project root.

**Known trade-off:** "Fresher or 2+ years" now reads as 2. No such string is in the current data.

## 2026-12-07: How should the API be deployed on Vercel?

**Evidence (Vercel Python runtime docs):** a stdlib server is a `BaseHTTPRequestHandler` class named
`handler` in `api/`. No port-binding `serve_forever()` mode is documented, and neither is serving `/`
and `/jobs` from one `api/` file. Relative paths resolve from the project root.

**Decision:** `api/index.py` plus two exact-path rewrites. No capture groups, so rewrites cannot add
query parameters that the strict parser would reject. No root `app.py`/`server.py`/`main.py`, which
Vercel treats as entrypoints.

**Verified on the live deployment (2026-12-07):** the handler receives the original path after the
rewrite; 60 requests matched the local `respond()` output exactly. Unmatched paths such as `/jobs/`
get Vercel's plain-text 404, not our JSON one.

**Accepted (owner):** `/data/jobs.json` and `/jobfeed/feed.py` are also served as static files; leave
it. The data is fictional and the repository is public. `*.md`, `tests/` and `vercel.json` are not served.

## 2026-12-07: What does `fresher_only=False` return?

**Evidence:** one dedupe across all posts would hide 15 of the 176 fresher posts behind newer senior
ones. **Decision:** dedupe fresher and non-fresher posts separately (259 results).
