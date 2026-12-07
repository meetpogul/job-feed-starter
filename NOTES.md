| Section | Item | Detail |
|---|---|---|
| Broke | Fresher feed | Wrong experience number; dedupe ran before filter; city/dedupe case-sensitive |
| Broke | Accuracy, tests | Months, decimals, `international` misread; older duplicate kept; `pytest -q` import error |
| Changed | Cleaning | Number before text, months to years, ignore case, filter then dedupe, latest kept |
| Changed | Search API | `search()` and a stdlib Vercel `handler` for `GET /`, `/jobs`; original tests unedited |
| Decided | Input | 400 on unknown, repeated, over-100-char or bad `fresher_only`; blank ignored, `123`/`null` are text |
| Decided | Output | Plain array, newest first; `fresher_only=false` dedupes levels apart so no fresher post hides |
| Threw away | Flask/FastAPI, pagination, Redis | Stdlib is enough; data is small and `ISSUE.md` does not ask for them |
| Threw away | Title filter, movable `load()` path | Eligibility follows experience; build runs from the project root |
