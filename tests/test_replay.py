import sqlite3
from collections import Counter
from contextlib import closing
from statistics import mean, stdev

import pytest

from bank_fraud.maturity import available_at
from bank_fraud.replay import replay
from bank_fraud.simulator import PUBLIC, Config, generate

TX = [
    (4, 100, 1, 2, 10),
    (2, 110, 1, 2, 10),
    (3, 110, 1, 3, 40),
    (1, 111, 3, 1, 20),
    (5, 120, 1, 2, 50),
    (6, 121, 2, 3, 10),
]
LOG = [(1, 1, 7, 100, 1), (2, 1, 8, 110, 0), (3, 1, 8, 115, 1), (4, 1, 9, 115, 1)]
SAVED = [(1, 2, 110), (1, 3, 90)]


def sample(path, tx=TX):
    with closing(sqlite3.connect(path / "events.sqlite")) as db:
        db.executescript(PUBLIC)
        db.executemany("INSERT INTO transfers VALUES(?,?,?,?,?,'INR')", tx)
        db.executemany("INSERT INTO logins VALUES(?,?,?,?,?)", LOG)
        db.executemany("INSERT INTO beneficiaries VALUES(?,?,?)", SAVED)
        db.commit()


def test_ties_cold_and_expiry(tmp_path):
    sample(tmp_path)
    rows = list(replay(tmp_path, [10]))
    assert [r["id"] for r in rows] == [4, 2, 3, 1, 5, 6]
    first, a, b, _, c, last = rows
    assert first["cold"] and first["mean"] is first["success_s"] is None
    assert first["new_device"] is last["first_after_new"] is None
    assert a["n"] == b["n"] == 1 and a["previous_s"] == 10
    assert a["hours"][0] == 1 and a["sd"] is None
    assert a["paid"] and not a["saved"] and b["saved"] and not b["paid"]
    assert a["flows"]["10"]["sender"]["out_count"] == 1
    assert a["flows"]["10"]["sender"]["failures"] == 0
    f = c["flows"]["10"]["sender"]
    assert (f["out_count"], f["out_paise"], f["in_paise"], f["recipients"]) == (
        2,
        50,
        20,
        2,
    )
    assert f["failures"] == 1 and c["payments"] == 2 and c["peer_age_s"] == 20
    assert c["new_device"] and c["first_after_new"] and c["devices"] == 3
    assert first["flows"]["10"]["sender"]["in_share"] is None
    assert last["flows"]["10"]["sender"]["in_share"] == 1


def test_variance(tmp_path):
    x = 10**17
    sample(tmp_path, [(i + 1, i, 1, 2, v) for i, v in enumerate([x, x, x + 1, x + 2])])
    *_, a, b = replay(tmp_path)
    assert a["sd"] == 0 and a["z"] is None
    assert b["sd"] == pytest.approx(stdev([x, x, x + 1]))
    assert b["z"] == pytest.approx(5 / 3 / b["sd"])


def test_future_and_truth(tmp_path, monkeypatch):
    sample(tmp_path)
    before = list(replay(tmp_path))
    with closing(sqlite3.connect(tmp_path / "events.sqlite")) as db:
        db.execute("INSERT INTO transfers VALUES(7,122,1,2,999,'INR')")
        db.execute("INSERT INTO logins VALUES(5,1,19,122,1)")
        db.execute("INSERT INTO beneficiaries VALUES(2,3,122)")
        db.commit()
    (tmp_path / "truth.sqlite").write_bytes(b"invalid")
    connect = sqlite3.connect

    def guarded(filename, **kwargs):
        assert filename.endswith("/events.sqlite?mode=ro")
        return connect(filename, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", guarded)
    assert before == list(replay(tmp_path))[:-1]
    assert list(replay(tmp_path)) == list(replay(tmp_path))
    with pytest.raises(ValueError):
        list(replay(tmp_path, [0]))


def reference(tx, log, saved, row, widths):
    """Intentionally scan all records. No production feature code."""
    key, t, a, b, x = row
    past = [r for r in tx if r[1] < t]
    paid = [r for r in past if r[2] == a]
    amounts = [r[4] for r in paid]
    peer = [r[1] for r in paid if r[3] == b]
    times = [r[1] for r in paid]
    hours = Counter(s // 3600 % 24 for s in times)
    attempts = [r for r in log if r[1] == a and r[3] < t]
    success = [r for r in attempts if r[4]]
    last = max((r[3] for r in success), default=None)
    new = first = None
    if last is not None:
        old = {r[2] for r in attempts if r[3] < last}
        new = any(r[2] not in old for r in success if r[3] == last)
        first = new and not any(s > last for s in times)
        if first and last in times:
            first = None
    m = mean(amounts) if amounts else None
    sd = stdev(amounts) if len(amounts) > 1 else None

    def flow(account, w):
        ins = [r for r in past if r[3] == account and r[1] >= t - w]
        outs = [r for r in past if r[2] == account and r[1] >= t - w]
        i = sum(r[4] for r in ins)
        o = sum(r[4] for r in outs)
        return dict(
            in_count=len(ins),
            out_count=len(outs),
            in_paise=i,
            out_paise=o,
            senders=len({r[2] for r in ins}),
            recipients=len({r[3] for r in outs}),
            in_share=i / (i + o) if i + o else None,
            out_share=o / (i + o) if i + o else None,
            failures=sum(
                r[1] == account and t - w <= r[3] < t and not r[4] for r in log
            ),
        )

    return dict(
        id=key,
        ts=t,
        sender=a,
        recipient=b,
        amount=x,
        saved=any(u == a and v == b and s < t for u, v, s in saved),
        n=len(paid),
        cold=len(paid) < 2,
        history_s=t - min(times) if times else None,
        previous_s=t - max(times) if times else None,
        mean=m,
        sd=sd,
        relative=x / m if m else None,
        z=(x - m) / sd if sd else None,
        hours=[hours[h] for h in range(24)],
        paid=bool(peer),
        payments=len(peer),
        peer_age_s=t - min(peer) if peer else None,
        login_attempts=len(attempts),
        devices=len({r[2] for r in attempts}),
        success_s=t - last if last is not None else None,
        new_device=new,
        first_after_new=first,
        flows={str(w): dict(sender=flow(a, w), recipient=flow(b, w)) for w in widths},
    )


@pytest.mark.parametrize("fixture", [True, False])
def test_reference(tmp_path, fixture):
    path = tmp_path / "run"
    if fixture:
        path.mkdir()
        sample(path)
    else:
        generate(path, Config(accounts=20, transactions=180, days=3))
    with closing(sqlite3.connect(path / "events.sqlite")) as db:
        tx = db.execute(
            "SELECT id,ts,sender,recipient,amount FROM transfers ORDER BY ts,id"
        ).fetchall()
        log = db.execute("SELECT * FROM logins").fetchall()
        saved = db.execute("SELECT * FROM beneficiaries").fetchall()
    widths = [10, 300, 3600, 86400, 604800, 2592000]
    for actual, row in zip(replay(path, widths), tx, strict=True):
        expected = reference(tx, log, saved, row, widths)
        for k in ("relative", "z", "sd", "mean"):
            assert actual.pop(k) == pytest.approx(expected.pop(k))
        assert actual == expected


def test_maturity():
    assert available_at(1) == 604801 and available_at(1, 0) == 1
    with pytest.raises(ValueError):
        available_at(1, -1)


def test_permutation_and_chunk_parity(tmp_path):
    from bank_fraud.replay import events, snapshots

    sample(tmp_path)
    original = list(replay(tmp_path, [10]))
    with closing(sqlite3.connect(tmp_path / "events.sqlite")) as db:
        cursor = events(db)

        def chunks():
            from itertools import islice

            while block := list(islice(cursor, 2)):
                yield from block

        assert original == list(snapshots(chunks(), [10]))
        db.execute("UPDATE transfers SET id=12 WHERE id=2")
        db.commit()

    def by_candidate(rows):
        return {
            (r["ts"], r["sender"], r["recipient"]): {
                k: v for k, v in r.items() if k != "id"
            }
            for r in rows
        }

    assert by_candidate(original) == by_candidate(replay(tmp_path, [10]))


def test_first_after_device(tmp_path):
    sample(tmp_path, [(1, 101, 1, 2, 10), (2, 102, 1, 2, 20), (3, 116, 1, 2, 30)])
    a, b, c = replay(tmp_path)
    assert a["first_after_new"] and not b["first_after_new"]
    assert c["first_after_new"] and c["success_s"] == 1
