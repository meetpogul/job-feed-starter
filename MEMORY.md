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
