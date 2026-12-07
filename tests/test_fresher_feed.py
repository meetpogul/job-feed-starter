"""fresher_feed must filter before deduping, so senior posts can't hide fresher ones."""
from jobfeed.feed import load, fresher_feed, is_fresher, normalize_city

def post(id, experience="Fresher", title="Data Analyst", city="Pune"):
    return {"id": id, "company": "Acme Labs", "title": title, "city": city,
            "experience": experience, "posted_on": "2026-11-01"}

def test_fresher_post_listed_after_a_senior_post_is_kept():
    jobs = [post("senior", "5+ years", city="Delhi"), post("fresher", city="New Delhi")]
    assert [j["id"] for j in fresher_feed(jobs)] == ["fresher"]

def test_fresher_duplicates_still_collapse_when_a_senior_post_matches():
    jobs = [post("senior", "5+ years"), post("a"), post("b", title="DATA ANALYST", city="PUNE")]
    assert [j["id"] for j in fresher_feed(jobs)] == ["a"]

def test_every_fresher_opening_in_the_data_is_in_the_feed():
    def key(j):
        return (j["company"].casefold(), j["title"].casefold(), normalize_city(j["city"]))

    jobs = load()
    assert {key(j) for j in fresher_feed(jobs)} == {key(j) for j in jobs if is_fresher(j)}
