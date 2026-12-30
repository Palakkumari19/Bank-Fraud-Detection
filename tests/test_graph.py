import random
import sqlite3
from contextlib import closing

import networkx as nx
import pytest

from bank_fraud.graph import Graphs, local
from bank_fraud.replay import replay
from bank_fraud.simulator import PUBLIC
from bank_fraud.traversal import bfs, components, dfs, reachable, temporal_paths


def manual():
    g = nx.MultiDiGraph()
    # Late parallel edge first. A global visited set would lose the valid route.
    for key, (a, b, t) in enumerate(
        [
            (1, 2, 9),
            (1, 2, 1),
            (2, 3, 5),
            (3, 1, 6),
            (2, 1, 4),
            (3, 4, 5),
            (4, 5, 2),
            (5, 4, 3),
        ],
        1,
    ):
        g.add_edge(a, b, key=key, amount=key * 100, ts=t)
    return g


def test_local():
    g = manual()
    assert local(g, 1) == dict(
        in_degree=2,
        out_degree=2,
        incoming_peers=2,
        outgoing_peers=1,
        in_paise=900,
        out_paise=300,
        reciprocal=1,
        repeated=1,
        neighbors=2,
    )
    assert not any(local(g, 99).values())


def test_incremental_reference():
    rng = random.Random(43)
    gs = Graphs([3, 10])
    history = []
    for t in range(1, 51):
        gs.advance(t)
        for width in gs.windows:
            ref = nx.MultiDiGraph()
            for ts, k, a, b, x in history:
                if t - width <= ts < t:
                    ref.add_edge(a, b, key=k, amount=x, ts=ts)
            assert nx.utils.graphs_equal(gs[width], ref)
            for node in ref:
                f = local(gs[width], node)
                assert f["out_paise"] == sum(
                    d["amount"] for *_, d in ref.out_edges(node, data=True)
                )
                assert f["in_degree"] == ref.in_degree(node)
                assert f["outgoing_peers"] == len(set(ref.successors(node)))
        rows = []
        for _ in range(rng.randrange(5)):
            a, b = rng.sample(range(1, 8), 2)
            rows.append((len(history) + 1, a, b, 100))
            history.append((t, *rows[-1]))
        gs.commit(rows)
    gs.advance(61)
    assert all(len(gs[w]) == 0 for w in gs.windows)


def test_duplicate_and_order():
    gs = Graphs([10])
    gs.advance(1)
    with pytest.raises(ValueError):
        gs.commit([(1, 1, 2, 100), (1, 3, 2, 200)])
    assert not gs[10]
    gs.commit([(1, 1, 2, 100)])
    with pytest.raises(ValueError):
        gs.advance(1)
    gs.advance(11)
    assert gs[10].has_edge(1, 2, 1)
    with pytest.raises(ValueError):
        gs.commit([(1, 2, 3, 200)])
    gs.commit([(2, 1, 2, 200)])
    gs.advance(12)
    assert set(gs[10].edges(keys=True)) == {(1, 2, 2)}


def test_replay_prefix(tmp_path):
    with closing(sqlite3.connect(tmp_path / "events.sqlite")) as db:
        db.executescript(PUBLIC)
        db.executemany(
            "INSERT INTO transfers VALUES(?,?,?,?,?,'INR')",
            [
                (1, 1, 1, 2, 100),
                (2, 5, 2, 3, 200),
                (3, 5, 3, 1, 300),
                (4, 6, 1, 2, 400),
            ],
        )
        db.commit()

        def collect():
            gs = Graphs([4])
            return [
                (row, sorted(gs[4].edges(keys=True)))
                for row in replay(tmp_path, graphs=gs)
            ]

        before = collect()
        assert [r for r, _ in before] == list(replay(tmp_path))
        assert [edges for _, edges in before] == [
            [],
            [(1, 2, 1)],
            [(1, 2, 1)],
            [(2, 3, 2), (3, 1, 3)],
        ]
        (tmp_path / "truth.sqlite").write_bytes(b"invalid")
        db.execute("INSERT INTO transfers VALUES(5,7,2,3,100,'INR')")
        db.commit()
        assert before == collect()[:-1]


def test_traversals():
    g = manual()
    assert bfs(g, 1) == {1: 0, 2: 1, 3: 2, 4: 3, 5: 4}
    assert set(components(g)) == {frozenset([1, 2, 3]), frozenset([4, 5])}
    for seed in range(4):
        g = nx.MultiDiGraph(nx.gnp_random_graph(25, 0.08, seed=seed, directed=True))
        for start in g:
            assert bfs(g, start) == dict(
                nx.single_source_shortest_path_length(g, start)
            )
            assert dfs(g, start) == list(nx.dfs_preorder_nodes(g, start))
            assert reachable(g, start, 4) == nx.has_path(g, start, 4)
        assert set(components(g)) == set(
            map(frozenset, nx.strongly_connected_components(g))
        )
    chain = nx.path_graph(1500, create_using=nx.MultiDiGraph)
    assert len(dfs(chain, 0)) == len(list(components(chain))) == 1500


def test_time_paths():
    g = manual()
    assert reachable(g, 1, 4) and not temporal_paths(g, 1, 4).paths
    assert not temporal_paths(g, 1, 3, hops=1).paths
    assert not temporal_paths(g, 1, 3, duration=3).paths
    result = temporal_paths(g, 1, 3, hops=2, duration=4)
    assert [[e.id for e in path] for path in result.paths] == [[2, 3]]
    assert not result.truncated
    assert temporal_paths(g, 1, 3, budget=1).truncated
    assert temporal_paths(g, 1, 2, limit=1).truncated
    for a in g:
        for b in g:
            if a == b:
                continue
            expected = set()
            for path in nx.all_simple_edge_paths(g, a, b, cutoff=4):
                ts = [g[u][v][k]["ts"] for u, v, k in path]
                if ts == sorted(set(ts)) and ts[-1] - ts[0] <= 6:
                    expected.add(tuple(k for _, _, k in path))
            actual = temporal_paths(g, a, b, duration=6, limit=100)
            assert {tuple(e.id for e in p) for p in actual.paths} == expected
