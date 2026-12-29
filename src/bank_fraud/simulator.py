"""Synthetic INR ledger. No detection or feature code belongs here."""

import json
import random
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path

START = 1735689600  # 2025-01-01 UTC
DAY = 86400
PUBLIC = """
CREATE TABLE customers(id INTEGER PRIMARY KEY CHECK(id>0),
 kind TEXT NOT NULL CHECK(kind IN ('individual','business'))) STRICT;
CREATE TABLE accounts(id INTEGER PRIMARY KEY CHECK(id>0),
 customer INTEGER NOT NULL REFERENCES customers, opened INTEGER NOT NULL,
 opening INTEGER NOT NULL CHECK(opening>=0)) STRICT;
CREATE TABLE beneficiaries(sender INTEGER REFERENCES accounts,
 recipient INTEGER REFERENCES accounts, added INTEGER NOT NULL,
 PRIMARY KEY(sender,recipient), CHECK(sender<>recipient)) STRICT;
CREATE TABLE devices(id INTEGER PRIMARY KEY CHECK(id>0),
 registered INTEGER NOT NULL) STRICT;
CREATE TABLE logins(id INTEGER PRIMARY KEY CHECK(id>0),
 account INTEGER NOT NULL REFERENCES accounts,
 device INTEGER NOT NULL REFERENCES devices, ts INTEGER NOT NULL,
 success INTEGER NOT NULL CHECK(success IN (0,1))) STRICT;
CREATE TABLE transfers(id INTEGER PRIMARY KEY CHECK(id>0), ts INTEGER NOT NULL,
 sender INTEGER NOT NULL REFERENCES accounts,
 recipient INTEGER NOT NULL REFERENCES accounts CHECK(recipient<>sender),
 amount INTEGER NOT NULL CHECK(amount>0),
 currency TEXT NOT NULL CHECK(currency='INR')) STRICT;
CREATE INDEX chronological ON transfers(ts,id);
CREATE INDEX sessions ON logins(ts,id);
"""
PRIVATE = """
CREATE TABLE episodes(id INTEGER PRIMARY KEY CHECK(id>0),
 family TEXT NOT NULL, variant TEXT NOT NULL,
 suspicious INTEGER NOT NULL CHECK(suspicious IN (0,1)),
 start INTEGER NOT NULL, end INTEGER NOT NULL CHECK(end>=start)) STRICT;
CREATE TABLE legs(transfer_id INTEGER PRIMARY KEY CHECK(transfer_id>0),
 episode INTEGER NOT NULL REFERENCES episodes) STRICT;
CREATE TABLE members(episode INTEGER REFERENCES episodes, account INTEGER,
 role TEXT NOT NULL CHECK(role IN ('target','peer','control')),
 PRIMARY KEY(episode,account)) STRICT;
CREATE TABLE access(login INTEGER PRIMARY KEY CHECK(login>0),
 episode INTEGER NOT NULL REFERENCES episodes) STRICT;
"""
FAMILIES = ("takeover", "collection", "cycle")


@dataclass(frozen=True)
class Config:
    accounts: int = 1000
    transactions: int = 10000
    days: int = 30
    repeats: int = 3
    seed: int = 42
    evaluation: bool = False

    def __post_init__(self):
        for value in (
            self.accounts,
            self.transactions,
            self.days,
            self.repeats,
            self.seed,
        ):
            if type(value) is not int or value < 1:
                raise ValueError("Expected positive integer settings")
        if self.accounts < 10 or self.transactions < 40 * self.repeats:
            raise ValueError("Need >=10 accounts and >=40 transfers per repeat")
        if type(self.evaluation) is not bool:
            raise ValueError("Invalid evaluation flag")


class Ledger:
    def __init__(self, db):
        self.db = db
        self.balances = dict(db.execute("SELECT id,opening FROM accounts"))
        self.last = START - 1

    def post(self, tx, ts, sender, recipient, amount):
        if any(type(i) is not int for i in (tx, ts, sender, recipient, amount)):
            raise ValueError("Use integers")
        if (
            ts < self.last
            or amount <= 0
            or sender == recipient
            or recipient not in self.balances
            or self.balances.get(sender, -1) < amount
        ):
            raise ValueError("Invalid or unfunded transfer")
        self.db.execute(
            "INSERT INTO transfers VALUES(?,?,?,?,?,'INR')",
            (tx, ts, sender, recipient, amount),
        )
        self.balances[sender] -= amount
        self.balances[recipient] += amount
        self.last = ts


def population(db, rng, cfg):
    people = range(1, cfg.accounts + 1)
    profiles = {}
    for i in people:
        kind = rng.choices(["individual", "business"], [9, 1])[0]
        weight, scale = (
            (6, 90000)
            if kind == "business"
            else rng.choice([(1, 8000), (2, 20000), (3, 35000)])
        )
        profiles[i] = (weight, scale, rng.sample(people, 5))
        db.execute("INSERT INTO customers VALUES(?,?)", (i, kind))
        db.execute(
            "INSERT INTO accounts VALUES(?,?,?,?)",
            (i, i, START - DAY, rng.randint(20000000, 50000000)),
        )
        db.execute("INSERT INTO devices VALUES(?,?)", (i, START - DAY))
    for i, (_, _, peers) in profiles.items():
        if i in peers:
            peers.remove(i)
        db.executemany(
            "INSERT INTO beneficiaries VALUES(?,?,?)",
            ((i, p, START - DAY) for p in peers),
        )
    return profiles


def episode(rng, people, family, variant):
    """Return ordered (sender, recipient, paise) legs and target accounts."""
    n = {"compact": 3, "spread": 4, "reserved": 5}[variant]
    actors = rng.sample(people, 2 * n)
    hub = actors[0]
    base = rng.randint(25000, 240000)
    if family == "takeover":
        return [
            (hub, p, rng.randint(base // 2, 2 * base)) for p in actors[1 : n + 1]
        ], {hub}
    if family == "collection":
        inbound = [(p, hub, rng.randint(base // 2, base)) for p in actors[1 : n + 1]]
        remaining = sum(x[2] for x in inbound) * rng.randint(75, 99) // 100
        outgoing = []
        for p in actors[n + 1 : -1]:
            value = rng.randint(remaining // 5, remaining // 2)
            outgoing.append((hub, p, value))
            remaining -= value
        return inbound + outgoing + [(hub, actors[-1], remaining)], {hub}
    ring = actors[:n]
    legs = []
    for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
        legs.append((a, b, base))
        base = base * rng.randint(90, 100) // 100
    return legs, set(ring)


def schedule(truth, rng, cfg, profiles):
    people = list(profiles)
    events = []
    sessions = []
    eid = 0
    for repeat in range(cfg.repeats):
        for family in FAMILIES:
            for flag in (0, 1):
                eid += 1
                variant = (
                    "reserved" if cfg.evaluation else ("compact", "spread")[repeat % 2]
                )
                legs, targets = episode(rng, people, family, variant)
                # Familiar counterparties and commercial hubs are more common
                # in benign examples, but neither property determines the label.
                if rng.random() < (0.25 if flag else 0.75):
                    hub = legs[0][1] if family == "collection" else legs[0][0]
                    if family == "collection":
                        businesses = [a for a in people if profiles[a][0] == 6]
                        if businesses:
                            other = rng.choice(businesses)
                            swap = {hub: other, other: hub}
                            legs = [
                                (swap.get(a, a), swap.get(b, b), v) for a, b, v in legs
                            ]
                            targets = {other}
                    else:
                        old = legs[0][1]
                        other = rng.choice(profiles[hub][2])
                        swap = {old: other, other: old}
                        legs = [(swap.get(a, a), swap.get(b, b), v) for a, b, v in legs]
                        targets = {swap.get(a, a) for a in targets}
                ts = start = rng.randrange(START + 3600, START + cfg.days * DAY - 18000)
                if family == "takeover":
                    # A device change also occurs during legitimate relocation.
                    sessions.append((start - rng.randint(30, 240), legs[0][0], eid))
                for i, (a, b, value) in enumerate(legs):
                    if i:
                        ts += rng.randint(15, 300 if variant == "compact" else 1800)
                    events.append((ts, a, b, value, eid))
                truth.execute(
                    "INSERT INTO episodes VALUES(?,?,?,?,?,?)",
                    (eid, family, variant, flag, start, ts),
                )
                for actor in sorted({p for leg in legs for p in leg[:2]}):
                    role = "target" if actor in targets else "peer"
                    truth.execute(
                        "INSERT INTO members VALUES(?,?,?)",
                        (eid, actor, role if flag else "control"),
                    )
    return events, sessions


def generate(path: Path, cfg=Config()):
    """Write a fresh run. Only a completed run has a config manifest."""
    path.mkdir(parents=True, exist_ok=False)
    rng = random.Random(f"{cfg.evaluation}/{cfg.seed}")
    with (
        closing(sqlite3.connect(path / "events.sqlite")) as db,
        closing(sqlite3.connect(path / "truth.sqlite")) as truth,
    ):
        for conn, schema in ((db, PUBLIC), (truth, PRIVATE)):
            conn.executescript("PRAGMA foreign_keys=ON;" + schema)
        profiles = population(db, rng, cfg)
        people = list(profiles)
        events, sessions = schedule(truth, rng, cfg, profiles)
        weights = [profiles[i][0] for i in people]
        for a in rng.choices(people, weights, k=cfg.transactions - len(events)):
            _, scale, peers = profiles[a]
            b = rng.choice(peers) if rng.random() < 0.7 else rng.choice(people)
            if a == b:
                b = rng.choice(peers)
            ts = rng.randrange(START, START + DAY * cfg.days)
            events.append((ts, a, b, int(scale * rng.lognormvariate(0, 0.7)) + 1, 0))
            if rng.random() < 0.35:
                sessions.append((ts - rng.randint(1, 300), a, 0))
        ledger = Ledger(db)
        for tx, (ts, a, b, value, eid) in enumerate(
            sorted(events, key=lambda x: x[0]), 1
        ):
            ledger.post(tx, ts, a, b, value)
            if eid:
                truth.execute("INSERT INTO legs VALUES(?,?)", (tx, eid))
        device = cfg.accounts
        for login, (ts, a, eid) in enumerate(sorted(sessions), 1):
            new = eid or rng.random() < 0.04
            if new:
                device += 1
                db.execute("INSERT INTO devices VALUES(?,?)", (device, ts))
            db.execute(
                "INSERT INTO logins VALUES(?,?,?,?,?)",
                (
                    login,
                    a,
                    device if new else a,
                    ts,
                    int(bool(eid) or rng.random() > 0.05),
                ),
            )
            if eid:
                truth.execute("INSERT INTO access VALUES(?,?)", (login, eid))
        db.commit()
        truth.commit()
    (path / "config.json").write_text(json.dumps(asdict(cfg), sort_keys=True))
