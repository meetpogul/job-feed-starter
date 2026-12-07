"""Job feed HTTP API: GET / (health) and GET /jobs?city=&q=&fresher_only=

Run locally from the project root: python -m api.index
"""
import json
import os
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from jobfeed.feed import load, search

ALLOWED_PARAMS = ("city", "q", "fresher_only")
MAX_VALUE_LENGTH = 100


def parse_query(query: str) -> tuple[str | None, str | None, bool]:
    """Return (city, q, fresher_only); raise ValueError for a malformed query."""
    params = parse_qs(query, keep_blank_values=True)
    for name, values in params.items():
        if name not in ALLOWED_PARAMS:
            raise ValueError(f"unknown parameter; allowed: {', '.join(ALLOWED_PARAMS)}")
        if len(values) > 1:
            raise ValueError(f"{name} was given more than once")
        if len(values[0]) > MAX_VALUE_LENGTH:
            raise ValueError(f"{name} is longer than {MAX_VALUE_LENGTH} characters")

    flag = params.get("fresher_only", [""])[0].strip().lower()
    if flag not in ("", "true", "false"):
        raise ValueError("fresher_only must be true or false")
    return params.get("city", [None])[0], params.get("q", [None])[0], flag != "false"


def respond(target: str) -> tuple[int, object]:
    """Map a request target such as '/jobs?city=Pune' to (status, JSON body)."""
    path, _, query = target.partition("?")
    if path == "/":
        return 200, {"message": "Welcome to the Job Feed API. It is running."}
    if path != "/jobs":
        return 404, {"error": "not found"}
    try:
        city, q, fresher_only = parse_query(query)
    except ValueError as error:
        return 400, {"error": str(error)}
    try:
        return 200, search(load(), city=city, role_contains=q, fresher_only=fresher_only)
    except Exception:
        traceback.print_exc()  # details go to the server log, not the client
        return 500, {"error": "internal server error"}


class handler(BaseHTTPRequestHandler):  # Vercel requires this exact name
    def do_GET(self) -> None:
        self._send(*respond(self.path))

    do_HEAD = do_GET

    def do_POST(self) -> None:
        self._send(405, {"error": "method not allowed"}, allow="GET, HEAD")

    do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_POST

    def _send(self, status: int, body: object, allow: str | None = None) -> None:
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        if allow:
            self.send_header("Allow", allow)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(payload)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Serving on http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()
