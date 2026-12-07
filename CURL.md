# cURL examples

Live API: https://job-feed-starter-omega.vercel.app

Commands use `curl.exe` for Windows PowerShell. On macOS or Linux, use `curl`.
Keep the quotes around each URL, because `&` has a special meaning in shells.

## 1. Health check

```powershell
curl.exe "https://job-feed-starter-omega.vercel.app/"
```

`200` `{"message": "Welcome to the Job Feed API. It is running."}`

## 2. City and role together

```powershell
curl.exe "https://job-feed-starter-omega.vercel.app/jobs?city=Pune&q=analyst"
```

`200`, 1 post:

```json
[{"id": "J156", "title": "Data Analyst", "company": "Acme Labs", "city": "Pune",
  "experience": "0-2 yrs", "posted_on": "2026-11-13", "url": "https://jobs.example.com/156"}]
```

## 3. City alias in any case

```powershell
curl.exe "https://job-feed-starter-omega.vercel.app/jobs?city=BANGALORE"
```

`200`, 24 posts, all with `"city": "Bengaluru"`.

## 4. Value with a space

```powershell
curl.exe "https://job-feed-starter-omega.vercel.app/jobs?city=New%20Delhi"
```

`200`, 29 posts.

## 5. Include experienced roles

```powershell
curl.exe "https://job-feed-starter-omega.vercel.app/jobs?fresher_only=false&city=Pune&q=senior"
```

`200`, 4 posts. Without `fresher_only=false`, only fresher-level posts are returned.

## 6. A number as the city

```powershell
curl.exe "https://job-feed-starter-omega.vercel.app/jobs?city=123"
```

`200` `[]` (searched as text, so nothing matches)

## 7. Misspelled parameter

```powershell
curl.exe -i "https://job-feed-starter-omega.vercel.app/jobs?citty=Pune"
```

`400` `{"error": "unknown parameter; allowed: city, q, fresher_only"}`

## 8. Invalid boolean

```powershell
curl.exe -i "https://job-feed-starter-omega.vercel.app/jobs?fresher_only=yes"
```

`400` `{"error": "fresher_only must be true or false"}`

## 9. Repeated parameter

```powershell
curl.exe -i "https://job-feed-starter-omega.vercel.app/jobs?city=Pune&city=Mumbai"
```

`400` `{"error": "city was given more than once"}`

## 10. Wrong method

```powershell
curl.exe -i -X POST "https://job-feed-starter-omega.vercel.app/jobs"
```

`405` `{"error": "method not allowed"}`
