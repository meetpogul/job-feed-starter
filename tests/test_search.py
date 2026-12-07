import pytest

from jobfeed.feed import load, search, fresher_feed, is_fresher

def post(id, experience="Fresher", posted_on="2026-11-01", title="Data Analyst", city="Pune"):
    return {"id": id, "company": "Acme Labs", "title": title, "city": city,
            "experience": experience, "posted_on": posted_on, "url": f"https://x/{id}"}

JOBS = [
    post("pune-analyst", posted_on="2026-11-05"),
    post("blr-dev", posted_on="2026-11-20", title="Backend Engineer", city="bangalore"),
    post("pune-senior", "5+ years", "2026-11-30"),
    post("remote-intern", "Internship", "2026-11-10", title="C++ Intern (R&D)", city="Remote"),
]

def ids(jobs):
    return [j["id"] for j in jobs]

def test_defaults_to_fresher_posts_newest_first():
    assert ids(search(JOBS)) == ["blr-dev", "remote-intern", "pune-analyst"]

def test_fresher_only_false_keeps_both_levels_of_the_same_opening():
    assert ids(search(JOBS, fresher_only=False)) == ["pune-senior", "blr-dev", "remote-intern", "pune-analyst"]

@pytest.mark.parametrize("city", ["Bengaluru", "bengaluru", "BANGALORE", "  Bangalore  "])
def test_city_ignores_case_spaces_and_aliases(city):
    assert ids(search(JOBS, city=city)) == ["blr-dev"]

def test_city_must_match_whole_name():
    assert search(JOBS, city="Pun") == []

@pytest.mark.parametrize("q", ["analyst", "ANALYST", " Analy "])
def test_role_contains_matches_part_of_title(q):
    assert ids(search(JOBS, role_contains=q)) == ["pune-analyst"]

@pytest.mark.parametrize("q", ["c++", "(r&d)", "++ i"])
def test_role_special_characters_are_plain_text(q):
    assert ids(search(JOBS, role_contains=q)) == ["remote-intern"]

@pytest.mark.parametrize("value", [".*", "%", "' OR 1=1 --", "null", "None", "123", "\x00", "पुणे"])
def test_unmatched_text_returns_empty_list(value):
    assert search(JOBS, city=value) == []
    assert search(JOBS, role_contains=value) == []

@pytest.mark.parametrize("blank", [None, "", "   "])
def test_blank_filters_are_ignored(blank):
    assert search(JOBS, city=blank, role_contains=blank) == search(JOBS)

def test_filters_combine():
    assert ids(search(JOBS, city="pune", role_contains="data", fresher_only=False)) == ["pune-senior", "pune-analyst"]
    assert search(JOBS, city="Pune", role_contains="engineer") == []

@pytest.mark.parametrize("name", ["city", "role_contains"])
@pytest.mark.parametrize("value", [123, 1.5, True, ["Pune"], {}, b"Pune"])
def test_non_string_filter_raises(name, value):
    with pytest.raises(TypeError, match=name):
        search(JOBS, **{name: value})

@pytest.mark.parametrize("value", [None, 0, 1, "false"])
def test_non_bool_fresher_only_raises(value):
    with pytest.raises(TypeError, match="fresher_only"):
        search(JOBS, fresher_only=value)

def test_no_jobs():
    assert search([]) == []
    assert search([], fresher_only=False) == []

def test_input_is_not_changed():
    jobs = [dict(j) for j in JOBS]
    search(jobs, city="bangalore", fresher_only=False)
    assert jobs == JOBS

def test_real_data():
    jobs = load()
    assert search(jobs) == fresher_feed(jobs)
    everything = search(jobs, fresher_only=False)
    assert {j["id"] for j in search(jobs)} <= {j["id"] for j in everything}
    assert any(not is_fresher(j) for j in everything)
    dates = [j["posted_on"] for j in everything]
    assert dates == sorted(dates, reverse=True)
