from jobfeed.feed import min_years, dedupe, fresher_feed

def post(id, experience="Fresher", posted_on="2026-11-01", title="Data Analyst", city="Pune"):
    return {"id": id, "company": "Acme Labs", "title": title, "city": city,
            "experience": experience, "posted_on": posted_on}

def test_numbers_win_over_fresher_and_intern_text():
    assert min_years("5+ years international sales") == 5
    assert min_years("Internship, 6 months") == 0.5

def test_text_is_used_when_there_is_no_number():
    assert min_years("Fresher") == 0
    assert min_years("Internship") == 0
    assert min_years("Freshers welcome") == 0
    assert min_years("") is None

def test_months_become_years():
    assert min_years("6 months") == 0.5
    assert min_years("6-12 months") == 0.5
    assert min_years("18 months") == 1.5
    assert min_years("6 months to 2 years") == 0.5
    assert min_years("1 year 6 months") == 1.5

def test_decimals_are_read_whole():
    assert min_years("0.5 years") == 0.5
    assert min_years("1.5-3 years") == 1.5

def test_batch_year_is_not_experience():
    assert min_years("Fresher (2026 batch)") == 0

def test_dedupe_keeps_latest_post():
    old, new = post("old", posted_on="2026-11-01"), post("new", posted_on="2026-11-20")
    assert [j["id"] for j in dedupe([old, new])] == ["new"]

def test_dedupe_keeps_first_listed_on_same_date():
    assert [j["id"] for j in dedupe([post("first"), post("copy")])] == ["first"]

def test_dedupe_treats_city_aliases_as_same_city():
    assert len(dedupe([post("a", city="bangalore"), post("b", city="Bengaluru")])) == 1

def test_feed_is_newest_first():
    jobs = [post("a", posted_on="2026-11-02", title="A"), post("b", posted_on="2026-11-30", title="B")]
    assert [j["id"] for j in fresher_feed(jobs)] == ["b", "a"]

def test_newer_senior_post_does_not_hide_fresher_post():
    jobs = [post("senior", "5+ years", "2026-11-30"), post("fresher", "Fresher", "2026-11-01")]
    assert [j["id"] for j in fresher_feed(jobs)] == ["fresher"]
