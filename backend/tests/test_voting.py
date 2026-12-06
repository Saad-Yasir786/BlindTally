import threading

import pytest
from sqlalchemy import inspect, text

from app import crypto
from app.db import engine

B = "/api/v1"


@pytest.fixture
def voters(make_user, as_user):
    return [as_user(make_user(f"v{i}@x.co")) for i in range(10)]


def vote(c, eid, cid):
    return c.post(f"{B}/elections/{eid}/vote", json={"candidate_id": cid})


def test_vote_happy_path_and_double_vote(voters, election):
    eid, (a, b, _) = election()
    r = vote(voters[0], eid, a)
    assert r.status_code == 201 and r.json()["data"] == {"election_id": eid}
    assert vote(voters[0], eid, a).status_code == 409
    assert vote(voters[0], eid, b).status_code == 409
    detail = voters[0].get(f"{B}/elections/{eid}").json()["data"]
    assert detail["has_voted"] is True and detail["state"] == "open"
    assert voters[1].get(f"{B}/elections/{eid}").json()["data"]["has_voted"] is False


def test_same_user_can_vote_in_another_election(voters, election):
    e1, (a, *_) = election()
    e2, (c, *_) = election(title="Other")
    assert vote(voters[0], e1, a).status_code == 201
    assert vote(voters[0], e2, c).status_code == 201


def test_rejects_bad_targets(voters, election):
    e1, (a, *_) = election()
    e2, (c, *_) = election(title="Other")
    scheduled, (s, *_) = election(open_h=3, close_h=6, title="Later")
    assert vote(voters[0], e1, c).status_code == 400
    assert vote(voters[0], e1, 999).status_code == 400
    assert vote(voters[0], 999, a).status_code == 404
    assert vote(voters[0], scheduled, s).status_code == 409
    for body in ({"candidate_id": "1"}, {"candidate_id": True}, {"candidate_id": 1.0}, {"candidate_id": 2**40}, {}, {"candidate_id": a, "user_id": 1}):
        assert voters[0].post(f"{B}/elections/{e1}/vote", json=body).status_code == 400


def test_parallel_votes_by_one_user_count_once(voters, election):
    eid, (a, *_) = election()
    out = []
    ts = [threading.Thread(target=lambda: out.append(vote(voters[0], eid, a).status_code)) for _ in range(8)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert sorted(out) == [201] + [409] * 7
    with engine.begin() as c:
        assert c.execute(text("select count(*) from ballots")).scalar() == 1
        assert c.execute(text("select count(*) from participation")).scalar() == 1


def test_parallel_votes_by_many_users_all_count(voters, election):
    eid, (a, b, _) = election()
    out = []
    ts = [threading.Thread(target=lambda c=c, i=i: out.append(vote(c, eid, (a, b)[i % 2]).status_code)) for i, c in enumerate(voters)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert out.count(201) == 10
    with engine.begin() as c:
        assert c.execute(text("select count(*) from ballots")).scalar() == 10


def test_ballots_are_anonymous():
    cols = lambda t: {c["name"] for c in inspect(engine).get_columns(t)}
    assert cols("ballots") == {"id", "election_id", "choice_enc"}
    assert cols("participation") == {"id", "election_id", "user_id"}


def test_ballot_tokens_leak_nothing(voters, election, admin):
    eid, (a, b, _) = election()
    for i, c in enumerate(voters[:6]):
        vote(c, eid, (a, b)[i % 2])
    with engine.begin() as c:
        toks = [r[0] for r in c.execute(text("select choice_enc from ballots"))]
    assert len(toks) == 6
    assert len({crypto.ballot_box.extract_timestamp(t.encode()) for t in toks}) == 1
    assert not any(t in (str(a), str(b)) for t in toks)


def test_results_gated_then_correct(voters, election, admin):
    eid, (a, b, z) = election()
    for i, c in enumerate(voters):
        vote(c, eid, a if i < 6 else b)
    assert voters[0].get(f"{B}/elections/{eid}/results").status_code == 403
    assert admin.get(f"{B}/elections/{eid}/results").status_code == 403
    assert admin.post(f"{B}/admin/elections/{eid}/close").status_code == 200
    assert vote(voters[0], eid, a).status_code == 409
    d = voters[0].get(f"{B}/elections/{eid}/results").json()["data"]
    assert [(r["name"], r["votes"]) for r in d["results"]] == [("Alice", 6), ("Bob", 4), ("Zero", 0)]
    assert d["total_ballots"] == d["total_voters"] == 10
    assert admin.get(f"{B}/elections/{eid}/results").status_code == 200


def test_results_for_expired_window(voters, election, admin):
    eid, (a, *_) = election()
    vote(voters[0], eid, a)
    with engine.begin() as c:
        c.execute(text("update elections set open_at = now() - interval '3 hours', close_at = now() - interval '1 hour'"))
    d = voters[1].get(f"{B}/elections/{eid}/results").json()["data"]
    assert d["election"]["state"] == "closed" and d["total_ballots"] == 1


def test_candidates_locked_once_voting_starts(voters, election, admin):
    eid, (a, *_) = election()
    assert admin.post(f"{B}/admin/elections/{eid}/candidates", json={"name": "Early"}).status_code == 201
    vote(voters[0], eid, a)
    assert admin.post(f"{B}/admin/elections/{eid}/candidates", json={"name": "Late"}).status_code == 409


def test_candidate_rules(admin, election):
    eid, _ = election()
    url = f"{B}/admin/elections/{eid}/candidates"
    assert admin.post(url, json={"name": "Alice"}).status_code == 409
    assert admin.post(url, json={"name": "  "}).status_code == 400
    assert admin.post(url, json={"name": "a\nb"}).status_code == 400
    assert admin.post(url, json={"name": "x" * 101}).status_code == 400
    for i in range(47):
        assert admin.post(url, json={"name": f"c{i}"}).status_code == 201
    assert admin.post(url, json={"name": "overflow"}).status_code == 409


def test_close_rules(admin, election):
    eid, _ = election()
    later, _ = election(open_h=3, close_h=6, title="Later")
    assert admin.post(f"{B}/admin/elections/{later}/close").status_code == 409
    assert admin.post(f"{B}/admin/elections/{eid}/close").status_code == 200
    assert admin.post(f"{B}/admin/elections/{eid}/close").status_code == 409
    assert admin.post(f"{B}/admin/elections/{eid}/candidates", json={"name": "Late"}).status_code == 409


@pytest.mark.parametrize(
    "patch",
    [
        {"open_at": "2030-01-01T10:00:00"},
        {"open_at": 1700000000},
        {"open_at": "tomorrow"},
        {"title": "ab"},
        {"title": "bad\x07title"},
        {"description": "a\x00b"},
        {"close_at": "9999-12-31T23:00:00-14:00"},
        {"open_at": "0001-01-01T00:00:00+14:00"},
        {"created_by": 1},
    ],
)
def test_election_validation(admin, patch):
    body = {"title": "Council", "open_at": "2026-01-01T00:00:00+00:00", "close_at": "2099-01-01T00:00:00+00:00", **patch}
    assert admin.post(f"{B}/admin/elections", json=body).status_code == 400


def test_election_window_rules(admin):
    mk = lambda a, b: admin.post(f"{B}/admin/elections", json={"title": "Council", "open_at": a, "close_at": b}).status_code
    assert mk("2099-01-02T00:00:00+00:00", "2099-01-01T00:00:00+00:00") == 400
    assert mk("2020-01-01T00:00:00+00:00", "2020-01-02T00:00:00+00:00") == 400
    assert mk("2026-01-01T00:00:00+05:00", "2099-01-02T00:00:00+05:00") == 201
