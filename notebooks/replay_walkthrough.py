"""Hand-sized example with synthetic IDs, UTC seconds and amounts in paise."""

from itertools import groupby

from bank_fraud.replay import snapshots

stream = [
    (0, "saved", 1, 1, 2, 0),
    (1, "login", 1, 1, 8, 1),
    (5, "transfer", 1, 1, 2, 100),
    (10, "transfer", 2, 1, 2, 200),
    (10, "transfer", 3, 1, 3, 300),
    (15, "transfer", 4, 2, 1, 50),
    (16, "transfer", 5, 1, 2, 400),
]
# Manual totals make the change after each timestamp visible independently.
totals = {i: 0 for i in (1, 2, 3)}
for t, group in groupby(snapshots(stream, [10]), key=lambda r: r["ts"]):
    batch = list(group)
    for r in batch:
        flow = r["flows"]["10"]["sender"]
        print(
            f"t={t} {r['sender']} -> {r['recipient']} amount={r['amount']}",
            f"prior n={r['n']} mean={r['mean']} saved={r['saved']}",
            f"paid={r['paid']} last 10s sent={flow['out_paise']}",
        )
    for r in batch:
        totals[r["sender"]] += r["amount"]
    print("After this second, lifetime sent by account", totals)
