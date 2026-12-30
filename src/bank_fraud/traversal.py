"""Iterative educational algorithms on a fixed directed snapshot."""

from collections import deque
from typing import NamedTuple

from bank_fraud.graph import Transfer


def bfs(g, start):
    """Map reachable nodes to minimum directed hop distance."""
    distance = {start: 0}
    queue = deque([start])
    while queue:
        a = queue.popleft()
        for b in g.successors(a):
            if b not in distance:
                distance[b] = distance[a] + 1
                queue.append(b)
    return distance


def _walk(adj, start, seen):
    """Yield (node, entering) at discovery and completion."""
    seen.add(start)
    stack = [(start, iter(adj[start]))]
    yield start, True
    while stack:
        node, children = stack[-1]
        for child in children:
            if child not in seen:
                seen.add(child)
                stack.append((child, iter(adj[child])))
                yield child, True
                break
        else:
            stack.pop()
            yield node, False


def dfs(g, start):
    return [v for v, entering in _walk(g.succ, start, set()) if entering]


def reachable(g, start, target):
    return start in g and any(
        v == target for v, enter in _walk(g.succ, start, set()) if enter
    )


def components(g):
    """Kosaraju using incoming adjacency for the second pass."""
    order = []
    seen = set()
    for root in g:
        if root not in seen:
            order.extend(v for v, enter in _walk(g.succ, root, seen) if not enter)
    seen.clear()
    for root in reversed(order):
        if root not in seen:
            yield frozenset(v for v, enter in _walk(g.pred, root, seen) if enter)


class Paths(NamedTuple):
    paths: list
    truncated: bool
    examined: int


def temporal_paths(g, start, target, *, hops=4, duration=3600, limit=10, budget=10000):
    """Enumerate simple nonempty paths with strict time order and work limits."""
    if any(type(i) is not int or i < 1 for i in (hops, limit, budget)) or (
        type(duration) is not int or duration < 0
    ):
        raise ValueError("Positive limits and nonnegative duration required")
    found = []
    scanned = 0
    if start not in g or target not in g:
        return Paths([], False, 0)

    def edges(a):
        return iter(g.out_edges(a, keys=True, data=True))

    stack = [edges(start)]
    path = []
    used = {start}
    while stack:
        for a, b, key, data in stack[-1]:
            if scanned == budget:
                return Paths(found, True, scanned)
            scanned += 1
            ts = data["ts"]
            if b in used or (
                path and (ts <= path[-1].ts or ts - path[0].ts > duration)
            ):
                continue
            edge = Transfer(key, a, b, data["amount"], ts)
            if b == target:
                found.append((*path, edge))
                if len(found) == limit:
                    return Paths(found, True, scanned)
            elif len(path) + 1 < hops:
                path.append(edge)
                used.add(b)
                stack.append(edges(b))
                break
        else:
            stack.pop()
            if path:
                used.remove(path.pop().recipient)
    return Paths(found, False, scanned)
