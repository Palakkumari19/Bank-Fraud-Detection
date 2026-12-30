"""Render two historical snapshots using eight invented accounts."""

from itertools import groupby
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from bank_fraud.graph import Graphs, local
from bank_fraud.traversal import bfs, components, dfs, temporal_paths

# minute, sender, recipient, rupees, bend, label x/y
ROWS = [
    (1, "A", "B", 90, 0.34, 0.76, 3.15),
    (3, "C", "D", 50, 0, 5, 2.23),
    (4, "A", "B", 70, -0.15, 1.75, 2.32),
    (5, "B", "C", 65, 0, 3.32, 2.91),
    (6, "C", "A", 40, 0, 2, 1.77),
    (7, "D", "E", 45, 0, 6.7, 2.93),
    (7, "C", "G", 20, 0, 4.46, 0.91),
    (8, "E", "F", 35, 0, 9.29, 2.93),
    (9, "F", "D", 30, 0, 8, 1.77),
    (10, "G", "H", 15, 0, 7.5, 0.42),
]
POS = dict(
    A=(0, 2),
    B=(2, 3.3),
    C=(4, 2),
    D=(6, 2),
    E=(8, 3.3),
    F=(10, 2),
    G=(6, 0.2),
    H=(9, 0.2),
)
INK = "#152b46"
TEAL = "#00766c"
ORANGE = "#b44918"


def draw(ax, g, minute):
    ax.set(xlim=(-0.6, 10.6), ylim=(-0.35, 4.1))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(
        f"09:{minute:02}    /    {len(g)} accounts, {g.number_of_edges()} transfers",
        loc="left",
        fontsize=14,
        color=INK,
        weight="bold",
    )
    groups = list(components(g))
    print(minute, "SCCs", sorted(sorted(c) for c in groups))
    for a, b, k, data in g.edges(keys=True, data=True):
        bend, x, y = ROWS[k - 1][-3:]
        color = TEAL if k in (1, 3, 4) else ORANGE if k == 2 else "#52677c"
        ax.annotate(
            "",
            POS[b],
            POS[a],
            arrowprops=dict(
                arrowstyle="-|>",
                color=color,
                shrinkA=16,
                shrinkB=16,
                lw=2,
                mutation_scale=15,
                connectionstyle=f"arc3,rad={bend}",
            ),
        )
        ax.text(
            x,
            y,
            f"{data['amount'] // 100} · :{data['ts'] // 60:02}",
            color=color,
            ha="center",
            va="center",
            fontsize=11,
            weight="bold",
        )
    for group in groups:
        color = (TEAL if "A" in group else "#57489a") if len(group) > 1 else INK
        for node in group:
            x, y = POS[node]
            ax.scatter(x, y, s=790, color=color, zorder=4)
            ax.text(
                x,
                y,
                node,
                color="white",
                ha="center",
                va="center",
                weight="bold",
                zorder=5,
            )


def main():
    state = Graphs([600])
    for minute, batch in groupby(enumerate(ROWS, 1), key=lambda r: r[1][0]):
        state.advance(minute * 60)
        state.commit((k, a, b, x * 100) for k, (_, a, b, x, *_) in batch)
    fig, axes = plt.subplots(2, 1, figsize=(12, 11))
    fig.subplots_adjust(top=0.87, bottom=0.14, hspace=0.24)
    fig.text(
        0.12,
        0.95,
        "How a payment network changes in four minutes",
        fontsize=20,
        color=INK,
        weight="bold",
    )
    fig.text(
        0.12,
        0.91,
        "10-minute history    /    Labels show INR · minute after 09:00 UTC"
        "    /    Teal and purple mark separate strongly connected groups.",
        color=INK,
    )
    state.advance(660)
    g = state[600]
    draw(axes[0], g, 11)
    print("A local", local(g, "A"))
    breadth = " ".join(bfs(g, "A"))
    depth = " ".join(dfs(g, "A"))
    for target in ("C", "D"):
        print("A to", target, temporal_paths(g, "A", target))
    state.commit([])
    state.advance(900)
    draw(axes[1], state[600], 15)
    fig.text(
        0.12,
        0.098,
        f"09:11    BFS from A    {breadth}          DFS from A    {depth}",
        color=INK,
        weight="bold",
    )
    fig.text(
        0.12,
        0.066,
        "A → B → C works via :01 or :04 then :05. "
        "C → D at :03 is too early to continue.",
        color=INK,
    )
    fig.text(
        0.12,
        0.035,
        "09:15    Both A → B transfers and C → D have expired. "
        "B → C at :05 remains on the boundary.",
        color=INK,
    )
    path = Path("artifacts/graph-walkthrough.png")
    fig.savefig(path, dpi=120)
    print(path)


if __name__ == "__main__":
    main()
