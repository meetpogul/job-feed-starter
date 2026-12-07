## What broke

- `0-2 yrs` judged on the last number; months, decimals and `international` misread
- City/duplicate cleaning case-sensitive; dedupe before filtering hid 12 openings; `pytest -q` failed

## What I changed

- Lowest number before text, months to years, ignore case, filter then keep the latest duplicate
- Added `search()` and `GET /`, `/jobs` on Vercel, with `conftest.py` and tests (originals unedited)
- 400 for bad parameters; `fresher_only=false` still includes every fresher result

## What I threw away

- Flask/FastAPI, pagination, Redis: stdlib is enough, data is small, none were asked for
- Title filtering, movable data path, blocking raw files: not needed here
