"""Rolling directed transfer graphs. All times are UTC seconds, amounts paise."""

from collections import deque
from typing import NamedTuple

import networkx as nx


class Transfer(NamedTuple):
    id: int
    sender: int
    recipient: int
    amount: int
    ts: int


class GraphWindow:
    def __init__(self, width):
        self.width = width
        self.graph = nx.MultiDiGraph()
        self.queue = deque()
        self.active = set()

    def insert(self, e):
        self.graph.add_edge(e.sender, e.recipient, key=e.id, amount=e.amount, ts=e.ts)
        self.queue.append(e)
        self.active.add(e.id)

    def expire(self, t):
        g = self.graph
        while self.queue and self.queue[0].ts < t - self.width:
            e = self.queue.popleft()
            g.remove_edge(e.sender, e.recipient, e.id)
            self.active.remove(e.id)
            for node in (e.sender, e.recipient):
                if not g.succ[node] and not g.pred[node]:
                    g.remove_node(node)


class Graphs:
    """One owner per replay. Query between advance and commit, or at replay yield."""

    def __init__(self, widths=(3600, 86400, 604800)):
        widths = tuple(widths)
        if not widths or any(type(w) is not int or w <= 0 for w in widths):
            raise ValueError("Expected positive whole seconds")
        self.windows = {w: GraphWindow(w) for w in sorted(set(widths))}
        self.time = None
        self.pending = False

    def advance(self, t):
        if self.pending or (self.time is not None and t <= self.time):
            raise ValueError("Commit each second once in increasing order")
        for window in self.windows.values():
            window.expire(t)
        self.time = t
        self.pending = True

    def commit(self, rows):
        if not self.pending:
            raise ValueError("Advance before committing")
        batch = []
        seen = set()
        active = self.windows[max(self.windows)].active
        for key, a, b, x in rows:
            if key in active or key in seen:
                raise ValueError("Duplicate active transaction ID")
            if a == b or type(x) is not int or x <= 0:
                raise ValueError("Invalid transfer")
            seen.add(key)
            batch.append(Transfer(key, a, b, x, self.time))
        for e in batch:
            for window in self.windows.values():
                window.insert(e)
        self.pending = False

    def __getitem__(self, width):
        return self.windows[width].graph


def local(g, node):
    """Compute on demand. Amount-weighted degrees equal the respective totals."""
    pred = g.pred[node] if node in g else {}
    succ = g.succ[node] if node in g else {}
    mutual = sum(b in pred for b in succ)
    return dict(
        in_degree=sum(map(len, pred.values())),
        out_degree=sum(map(len, succ.values())),
        incoming_peers=len(pred),
        outgoing_peers=len(succ),
        in_paise=g.in_degree(node, weight="amount") if pred else 0,
        out_paise=g.out_degree(node, weight="amount") if succ else 0,
        reciprocal=mutual,
        repeated=sum(len(keys) > 1 for adj in (pred, succ) for keys in adj.values()),
        neighbors=len(pred) + len(succ) - mutual,
    )
