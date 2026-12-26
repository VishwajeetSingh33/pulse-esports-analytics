"""Synthetic sessions only. Each match occupies a separate one-hour slot."""

import random, csv

r = random.Random(701)
with open("data/synthetic.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        "viewer fixture cup game stage team device arrival departure stalled chats creative impression clicked".split()
    )
    for i, cup in enumerate(["Jaipur", "Pune", "Delhi", "Mumbai"]):
        for j, n in enumerate([3600, 4000, 5100, 5300, 7000]):
            k = i * 5 + j + 1
            for viewer in r.sample(range(1, 38001), n):
                team = r.choice(
                    [
                        ("Lynx", "Ember"),
                        ("Halo", "Volt"),
                        ("Lynx", "Volt"),
                        ("Halo", "Ember"),
                        ("Lynx", "Halo"),
                    ][j]
                )
                phone = r.random() < 0.66
                a = 0 if r.random() < 0.41 else r.randint(1, 26)
                b = min(60, a + int(r.expovariate(1 / (76 if j == 4 else 54))) + 2)
                ad = r.choice(["Overlay", "Spot"])
                imp = int(a <= 20 < b)
                click = int(imp and r.random() < (0.037 if ad == "Overlay" else 0.019))
                if imp and ad == "Spot" and r.random() < 0.065:
                    b = min(b, 21)
                # Playback stall assigned only to sessions still present at minute 32.
                p = {3: 0.61, 9: 0.48, 13: 0.35, 19: 0.23}.get(k, 0.045)
                stall = int(b > 32 and r.random() < p * (1.14 if phone else 0.73))
                if stall and r.random() < 0.69:
                    b = min(b, r.randint(33, 35))
                chats = int(
                    (b - a)
                    * r.expovariate(1)
                    * (0.091 if i % 2 else 0.073)
                    * (1.36 if team == "Volt" else 1)
                )
                w.writerow(
                    [
                        viewer,
                        f"M{k:02}",
                        cup,
                        ["Rift", "Siege"][i % 2],
                        ["Group", "Group", "Semifinal", "Semifinal", "Final"][j],
                        team,
                        "Mobile" if phone else "Desktop",
                        a,
                        b,
                        stall,
                        chats,
                        ad,
                        imp,
                        click,
                    ]
                )
