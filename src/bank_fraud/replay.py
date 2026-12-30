"""Stream v1 observable events and yield detached pre-transfer snapshots."""

import sqlite3
from collections import Counter, defaultdict, deque
from contextlib import closing
from dataclasses import dataclass, field
from heapq import merge
from itertools import groupby
from math import sqrt
from pathlib import Path

WINDOWS = (300, 3600, 86400, 604800, 2592000)


@dataclass(slots=True)
class Flow:
    incoming: Counter = field(default_factory=Counter)
    outgoing: Counter = field(default_factory=Counter)
    received: int = 0
    sent: int = 0
    credits: int = 0
    debits: int = 0
    failed: int = 0

    def view(self):
        total = self.received + self.sent
        return dict(
            in_count=self.credits,
            out_count=self.debits,
            in_paise=self.received,
            out_paise=self.sent,
            senders=len(self.incoming),
            recipients=len(self.outgoing),
            in_share=self.received / total if total else None,
            out_share=self.sent / total if total else None,
            failures=self.failed,
        )


def adjust(counter, key, delta):
    counter[key] += delta
    if not counter[key]:
        del counter[key]


class Window:
    def __init__(self, width):
        self.width = width
        self.queue = deque()
        self.flows = defaultdict(Flow)

    def change(self, event, delta):
        _, kind, _, a, b, value = event
        src = self.flows[a]
        if kind == "login":
            src.failed += delta
        else:
            dst = self.flows[b]
            src.sent += delta * value
            dst.received += delta * value
            src.debits += delta
            dst.credits += delta
            adjust(src.outgoing, b, delta)
            adjust(dst.incoming, a, delta)
        if delta < 0:
            for account in (a,) if kind == "login" else (a, b):
                f = self.flows[account]
                if not (f.credits or f.debits or f.failed):
                    del self.flows[account]

    def expire(self, t):
        while self.queue and self.queue[0][0] < t - self.width:
            self.change(self.queue.popleft(), -1)

    def add(self, event):
        self.queue.append(event)
        self.change(event, 1)


@dataclass(slots=True)
class Profile:
    n: int = 0
    total: int = 0
    squares: int = 0
    first: int | None = None
    last: int | None = None
    hours: list = field(default_factory=lambda: [0] * 24)
    peers: dict = field(default_factory=dict)
    devices: set = field(default_factory=set)
    success: int | None = None
    new: bool | None = None
    attempts: int = 0

    def pay(self, t, b, x):
        if not self.n:
            self.first = t
        self.n += 1
        self.total += x
        self.squares += x * x
        self.last = t
        self.hours[t // 3600 % 24] += 1
        count, start = self.peers.get(b, (0, t))
        self.peers[b] = (count + 1, start)

    def view(self, t, b, x):
        n = self.n
        # Exact numerator avoids cancellation even for very large similar amounts.
        spread = n * self.squares - self.total**2
        sd = sqrt(spread / (n * (n - 1))) if n >= 2 else None
        count, start = self.peers.get(b, (0, None))
        first_new = self.new
        if self.success is not None and self.last is not None:
            if self.last > self.success:
                first_new = False
            elif self.last == self.success and self.new:
                first_new = None
        return dict(
            n=n,
            cold=n < 2,
            history_s=t - self.first if n else None,
            previous_s=t - self.last if n else None,
            mean=self.total / n if n else None,
            sd=sd,
            relative=x * n / self.total if self.total else None,
            z=(x * n - self.total) / n / sd if sd else None,
            hours=self.hours.copy(),
            paid=count > 0,
            payments=count,
            peer_age_s=t - start if count else None,
            login_attempts=self.attempts,
            devices=len(self.devices),
            success_s=t - self.success if self.success is not None else None,
            new_device=self.new,
            first_after_new=first_new,
        )


def events(db):
    # Each cursor is ordered. The kind and ID only stabilize output within ties.
    return merge(
        db.execute("""SELECT ts,'transfer',id,sender,recipient,amount
                   FROM transfers ORDER BY ts,id"""),
        db.execute("""SELECT ts,'login',id,account,device,success
                   FROM logins ORDER BY ts,id"""),
        db.execute("""SELECT added,'saved',sender,sender,recipient,0
                   FROM beneficiaries ORDER BY added,sender,recipient"""),
    )


def replay(directory: Path, windows=WINDOWS, *, graphs=None):
    widths = tuple(windows)
    if not widths or any(type(w) is not int or w <= 0 for w in widths):
        raise ValueError("Expected positive integer window widths")
    path = directory / "events.sqlite"
    if path.is_symlink():
        raise ValueError("Expected a regular events file")
    with closing(
        sqlite3.connect(path.absolute().as_uri() + "?mode=ro", uri=True)
    ) as db:
        db.execute("BEGIN")
        yield from snapshots(events(db), sorted(set(widths)), graphs=graphs)


def snapshots(stream, widths, *, graphs=None):
    profiles = defaultdict(Profile)
    saved = set()
    windows = {w: Window(w) for w in widths}
    for t, rows in groupby(stream, key=lambda r: r[0]):
        batch = list(rows)
        if graphs is not None:
            graphs.advance(t)
        for window in windows.values():
            window.expire(t)
        for _, kind, key, a, b, x in batch:
            if kind == "transfer":
                yield dict(
                    id=key,
                    ts=t,
                    sender=a,
                    recipient=b,
                    amount=x,
                    saved=(a, b) in saved,
                    **profiles[a].view(t, b, x),
                    flows={
                        str(w): {
                            "sender": win.flows[a].view(),
                            "recipient": win.flows[b].view(),
                        }
                        for w, win in windows.items()
                    },
                )
        if graphs is not None:
            graphs.commit(
                (key, a, b, x) for _, kind, key, a, b, x in batch if kind == "transfer"
            )
        # Successful devices are compared to the set before this whole group.
        successes = defaultdict(set)
        for event in batch:
            _, kind, _, a, b, x = event
            if kind == "saved":
                saved.add((a, b))
                continue
            if kind == "login" and x:
                successes[a].add(b)
                continue
            if kind == "transfer":
                profiles[a].pay(t, b, x)
            for window in windows.values():
                window.add(event)
        for a, devices in successes.items():
            p = profiles[a]
            p.success = t
            p.new = bool(devices - p.devices)
        for _, kind, _, a, b, _ in batch:
            if kind == "login":
                profiles[a].attempts += 1
                profiles[a].devices.add(b)
