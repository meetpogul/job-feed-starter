| Section | Item | Detail |
|---|---|---|
| Broke | Missing freshers | `0-2 yrs`/`1-3 years` judged on the last number; dedupe ran before the filter |
| Broke | Inaccurate matching | City/dedupe case-sensitive; months, decimals and `international` misread |
| Broke | Stale posts, tests | Older duplicate kept; `pytest -q` could not import `jobfeed` |
| Changed | Experience | Lowest number wins, months become years, text match only when no number |
| Changed | Feed | Case-insensitive cleaning, filter then dedupe, latest `posted_on` kept, newest first |
| Changed | Tests | Added root `conftest.py` and edge-case tests; original tests unedited |
| Threw away | Title filtering | Eligibility follows required experience, so "Senior" titles stay |
| Threw away | Path-independent `load()` | Build runs from the project root |
