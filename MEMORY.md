# MEMORY

## 2026-12-07: Should `fresher_feed` dedupe before or after filtering?

**Question:** Freshers were still missing after the three test-covered bugs were understood.

**Evidence (data/jobs.json, 325 posts, 224 of them fresher):** posts sharing company + title + city
often differ in experience (e.g. J065 "5+ years" and J110 "Fresher"). Dedupe-then-filter gave 164
posts; filter-then-dedupe gave 176. The 12 lost openings existed only as fresher posts hidden behind
an earlier senior one.

**Decision:** filter first, then dedupe. `dedupe` itself keeps its "first one wins" behaviour.
