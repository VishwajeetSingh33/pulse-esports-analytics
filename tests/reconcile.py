"""Independent CSV aggregation for the ten published answers."""

import csv, json
from collections import Counter, defaultdict

d = json.load(open("data/results.json"))
assert len(d) == 20
groups = defaultdict(Counter)
people = set()
keys = set()
curve = Counter()
for x in csv.DictReader(open("data/synthetic.csv")):
    f = x["fixture"]
    key = (f, x["viewer"])
    assert key not in keys
    keys.add(key)
    people.add(x["viewer"])
    a, b = int(x["arrival"]), int(x["departure"])
    assert 0 <= a < b <= 60 and int(x["clicked"]) <= int(x["impression"]) == int(
        a <= 20 < b
    )
    assert not int(x["stalled"]) or a <= 32 < b
    curve.update((f, m) for m in range(a, b))
    vals = dict(
        n=1,
        minutes=b - a,
        finishes=int(b == 60),
        chats=int(x["chats"]),
        eligible=int(b > 32),
        lost=int(32 < b <= 35),
        stalls=int(x["stalled"]),
        clicks=int(x["clicked"]),
        impressions=int(x["impression"]),
    )
    for k in [
        "all",
        f,
        x["cup"],
        x["stage"],
        x["device"],
        x["team"],
        x["game"],
        x["creative"],
        x["stage"] + x["stalled"],
    ]:
        groups[k].update(vals)


def check(r, k, group, a, b, mult=100):
    g = groups[group]
    assert abs(r[k] - mult * g[a] / g[b]) <= 0.00501, (k, group)


r = d["01"][0]
assert len(keys) == r["sessions"] == 100000 and len(people) == r["reach"]
check(r, "minutes", "all", "minutes", "n", 1)
check(r, "completion", "all", "finishes", "n")
assert len(d["03"]) == 1200
for x in d["03"]:
    assert x["ccv"] == curve[x["fixture"], x["m"]]
p = d["02"][0]
assert p["ccv"] == max(curve.values()) == curve[p["fixture"], p["m"]]
for x in d["04"]:
    assert groups[x["cup"]]["minutes"] == x["minutes"]
for x in d["05"]:
    check(x, "loss", x["stage"], "lost", "eligible")
for x in d["06"]:
    for k in [
        "minutes",
        "eligible",
        "lost",
        "stalls",
        "finishes",
        "impressions",
        "clicks",
        "chats",
    ]:
        assert x[k] == groups[x["fixture"]][k]
for x in d["07"]:
    check(x, "loss", x["fixture"], "lost", "eligible")
for x in d["08"]:
    check(x, "loss", "Semifinal" + str(x["stalled"]), "lost", "eligible")
for x in d["09"]:
    check(x, "incidence", x["device"], "stalls", "eligible")
for k, col in [("10", "game"), ("11", "team")]:
    for x in d[k]:
        check(x, "per_hour", x[col], "chats", "minutes", 60)
for x in d["12"]:
    check(x, "ctr", x["creative"], "clicks", "impressions")
print("PASS: CSV reconciles with headline SQL metrics and all 1200 concurrent counts.")
