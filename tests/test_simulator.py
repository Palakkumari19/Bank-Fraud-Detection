import sqlite3
from contextlib import closing

import pytest

from bank_fraud.simulator import PUBLIC, START, Config, Ledger, generate


@pytest.fixture
def run(tmp_path):
    path = tmp_path / "sample"
    generate(path, Config(accounts=50, transactions=300))
    with closing(sqlite3.connect(path / "events.sqlite")) as db:
        db.execute("ATTACH DATABASE ? AS t", (str(path / "truth.sqlite"),))
        yield db


def test_reproducible(tmp_path):
    def snapshot(i, seed):
        path = tmp_path / str(i)
        generate(path, Config(accounts=20, transactions=150, seed=seed))
        outputs = []
        for name in ("events", "truth"):
            with closing(sqlite3.connect(path / f"{name}.sqlite")) as db:
                outputs.append(list(db.iterdump()))
        return outputs

    assert snapshot(1, 1) == snapshot(2, 1) != snapshot(3, 2)


def test_conservation_and_order(run):
    balances = dict(run.execute("SELECT id,opening FROM accounts"))
    total = sum(balances.values())
    last = START
    rows = run.execute("SELECT * FROM transfers ORDER BY id").fetchall()
    assert len(rows) == 300
    for i, (tx, ts, a, b, value, currency) in enumerate(rows, 1):
        assert tx == i and ts >= last and currency == "INR" and a != b
        last = ts
        balances[a] -= value
        balances[b] += value
        assert balances[a] >= 0
    assert sum(balances.values()) == total


def test_schema_and_relationships(run):
    assert not run.execute("PRAGMA foreign_key_check").fetchall()
    assert not run.execute("PRAGMA t.foreign_key_check").fetchall()
    assert not run.execute("""SELECT 1 FROM logins l JOIN devices d ON l.device=d.id
        JOIN accounts a ON a.id=l.account
        WHERE ts<registered OR ts<opened""").fetchall()
    assert run.execute("SELECT count(*) FROM beneficiaries").fetchone()[0] >= 200
    assert not run.execute("""SELECT 1 FROM members m LEFT JOIN accounts a
        ON a.id=m.account WHERE a.id IS NULL""").fetchall()
    for amount, code in [(1.2, "INR"), (1, "USD"), (None, "INR")]:
        with pytest.raises(sqlite3.IntegrityError):
            run.execute(
                "INSERT INTO transfers VALUES(999,?,1,2,?,?)", (START, amount, code)
            )


def test_separation(run):
    names = {
        r[0]
        for r in run.execute("SELECT name FROM main.sqlite_master WHERE type='table'")
    }
    assert names == {
        "customers",
        "accounts",
        "devices",
        "logins",
        "beneficiaries",
        "transfers",
    }
    assert [r[1] for r in run.execute("PRAGMA table_info(transfers)")] == [
        "id",
        "ts",
        "sender",
        "recipient",
        "amount",
        "currency",
    ]


def test_rejections_atomic():
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(PUBLIC)
        db.executemany(
            "INSERT INTO accounts VALUES(?,?,?,100)", [(1, 1, START), (2, 2, START)]
        )
        ledger = Ledger(db)
        ledger.post(1, START, 1, 2, 50)
        for a, b, v in [
            (1, 1, 2),
            (1, 2, -1),
            (1, 2, 0),
            (1, 2, 51),
            (3, 1, 1),
            (1, 3, 1),
            (1, 2, 1.5),
        ]:
            with pytest.raises(ValueError):
                ledger.post(2, START, a, b, v)
        with pytest.raises(ValueError):
            ledger.post(2, START - 1, 1, 2, 1)
        with pytest.raises(sqlite3.IntegrityError):
            ledger.post(1, START + 1, 1, 2, 1)
        assert ledger.balances == {1: 50, 2: 150} and ledger.last == START


def test_episodes(run):
    seen = set()
    for i, f, v, flag, start, end in run.execute("SELECT * FROM episodes"):
        seen.add((f, v, flag))
        rows = run.execute(
            """SELECT sender,recipient,ts FROM transfers JOIN legs
            ON transfers.id=transfer_id WHERE episode=? ORDER BY ts""",
            (i,),
        ).fetchall()
        a, b, t = zip(*rows, strict=True)
        assert t[0] == start and t[-1] == end and list(t) == sorted(set(t))
        roles = dict(
            run.execute("SELECT account,role FROM members WHERE episode=?", (i,))
        )
        assert set(roles) == set(a + b)
        assert ("target" in roles.values()) == bool(flag)
        if f == "cycle":
            assert b == a[1:] + a[:1] and len(set(a)) == len(a)
        elif f == "collection":
            hub = b[0]
            n = b.count(hub)
            assert n >= 3 and set(b[:n]) == {hub} and set(a[n:]) == {hub}
        else:
            assert len(set(a)) == 1 and len(set(b)) == len(b)
            assert run.execute(
                """SELECT 1 FROM access JOIN logins ON login=logins.id
                JOIN devices ON device=devices.id WHERE episode=? AND success=1
                AND account=? AND registered=ts AND ts<?""",
                (i, a[0], start),
            ).fetchone()
    assert len(seen) == 12 and all(v != "reserved" for _, v, _ in seen)


def test_reserved(tmp_path):
    path = tmp_path / "fixture"
    generate(path, Config(accounts=15, transactions=150, seed=99, evaluation=True))
    with closing(sqlite3.connect(path / "truth.sqlite")) as db:
        assert db.execute("SELECT DISTINCT variant FROM episodes").fetchall() == [
            ("reserved",)
        ]
    with pytest.raises(FileExistsError):
        generate(path)
    with pytest.raises(ValueError):
        Config(accounts=9)
