import json
import threading
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer

import pytest

import api.index
from api.index import handler, parse_query, respond
from jobfeed.feed import load, search

def test_parse_query_defaults():
    assert parse_query("") == (None, None, True)

def test_parse_query_decodes_values():
    assert parse_query("city=New+Delhi&q=c%2B%2B&fresher_only=FALSE") == ("New Delhi", "c++", False)

def test_parse_query_blank_values():
    assert parse_query("city=&q=&fresher_only=") == ("", "", True)

def test_parse_query_length_boundary():
    assert parse_query("q=" + "a" * 100)[1] == "a" * 100
    with pytest.raises(ValueError, match="longer than 100"):
        parse_query("q=" + "a" * 101)

@pytest.mark.parametrize("query, message", [
    ("citty=Pune", "unknown parameter"),
    ("City=Pune", "unknown parameter"),
    ("city[]=Pune", "unknown parameter"),
    ("city=Pune&city=Mumbai", "more than once"),
    ("city=&city=", "more than once"),
    ("fresher_only=yes", "true or false"),
    ("fresher_only=0", "true or false"),
    ("fresher_only=null", "true or false"),
])
def test_malformed_query_is_400(query, message):
    status, body = respond(f"/jobs?{query}")
    assert status == 400
    assert message in body["error"]

def test_health():
    assert respond("/") == (200, {"message": "Welcome to the Job Feed API. It is running."})

@pytest.mark.parametrize("path", ["/nope", "/jobs/", "/JOBS", "//jobs", "/api/index", "/data/jobs.json"])
def test_unknown_path_is_404(path):
    assert respond(path) == (404, {"error": "not found"})

def test_jobs_uses_search():
    assert respond("/jobs?city=Pune&q=analyst") == (200, search(load(), city="Pune", role_contains="analyst"))

def test_load_failure_is_500_without_details(monkeypatch):
    def broken():
        raise OSError("secret path")

    monkeypatch.setattr(api.index, "load", broken)
    assert respond("/jobs") == (500, {"error": "internal server error"})

@pytest.fixture(scope="module")
def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield httpd.server_address[1]
    httpd.shutdown()
    httpd.server_close()

def request(port, method, target):
    connection = HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.request(method, target)
        response = connection.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        connection.close()

def test_http_get(server):
    status, headers, body = request(server, "GET", "/jobs?city=bangalore")
    assert status == 200
    assert headers["Content-Type"] == "application/json; charset=utf-8"
    assert int(headers["Content-Length"]) == len(body)
    jobs = json.loads(body)
    assert jobs and {j["city"] for j in jobs} == {"Bengaluru"}

def test_http_head_has_no_body(server):
    status, headers, body = request(server, "HEAD", "/")
    assert (status, body) == (200, b"")
    assert int(headers["Content-Length"]) > 0

@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
def test_http_other_methods_are_405(server, method):
    status, headers, body = request(server, method, "/jobs")
    assert status == 405
    assert headers["Allow"] == "GET, HEAD"
    assert json.loads(body) == {"error": "method not allowed"}
