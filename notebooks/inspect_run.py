"""Read-only offline audit. Never import this into feature code."""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def inspect(path):
    with closing(
        sqlite3.connect((path / "events.sqlite").as_uri() + "?mode=ro", uri=True)
    ) as db:
        db.execute(
            "ATTACH DATABASE ? AS truth",
            ((path / "truth.sqlite").as_uri() + "?mode=ro",),
        )
        for table in (
            "customers",
            "accounts",
            "beneficiaries",
            "devices",
            "logins",
            "transfers",
            "episodes",
            "members",
            "legs",
            "access",
        ):
            print(table, db.execute(f"SELECT count(*) FROM {table}").fetchone()[0])
        print(
            "customer mix",
            db.execute("SELECT kind,count(*) FROM customers GROUP BY kind").fetchall(),
        )
        print(
            "UTC bounds, active senders, extra tied rows",
            db.execute("""
            SELECT datetime(min(ts),'unixepoch'),datetime(max(ts),'unixepoch'),
            count(distinct sender),count(*)-count(distinct ts) FROM transfers
            """).fetchone(),
        )
        print("family, suspicious, episodes, legs")
        for row in db.execute("""SELECT family,suspicious,count(distinct episode),
             count(*) FROM episodes JOIN legs ON episode=id
             GROUP BY family,suspicious ORDER BY family,suspicious"""):
            print(*row)
        balances = dict(db.execute("SELECT id,opening FROM accounts"))
        opening = sum(balances.values())
        volume = last = 0
        low = min(balances.values())
        for ts, a, b, value in db.execute(
            "SELECT ts,sender,recipient,amount FROM transfers ORDER BY id"
        ):
            if ts < last or balances[a] < value or value <= 0 or a == b:
                raise ValueError("Ledger violation")
            balances[a] -= value
            balances[b] += value
            low = min(low, balances[a])
            volume += value
            last = ts
        print(
            "paise volume, opening, closing, minimum observed balance",
            volume,
            opening,
            sum(balances.values()),
            low,
        )
        if opening != sum(balances.values()):
            raise ValueError("Unbalanced ledger")


if __name__ == "__main__":
    inspect(Path(sys.argv[1]).resolve())
