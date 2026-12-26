"""Generate evidence cards. Optional Gemini routing returns only an index."""

import json, os, sys, urllib.request, re
from pathlib import Path

d = json.loads(Path("data/results.json").read_text())
a, p, t, s, g, h, b, c, m, u, v, w = [
    d[k][0] for k in "01 02 04 05 10 11 09 12 07 08 14 06".split()
]
z = d["08"][1]
rank = ", ".join(f"{i['fixture']} ({i['loss']}%)" for i in d["07"])
cards = []


def add(q, tags, answer, source, idea=""):
    cards.append(dict(q=q, tags=tags, fact=answer, sql=source, idea=idea))


add(
    "Why did viewers leave during the semifinals and which matches had the highest drop-off?",
    "semifinal semis decline dropoff loss exits worst matches why stalls interruptions",
    f"From minute 32 to 35, semifinals lost {s['loss']}% of active viewers versus {d['05'][1]['loss']}% in groups. Largest match losses overall were {rank}. Among semifinal viewers, {z['loss']}% with a stall left versus {u['loss']}% without one.",
    "05, 07, 08",
    "Playback disruption may explain the gap. The simulator deliberately links stalls and exits. Check player logs and test a fallback feed before drawing conclusions about real viewers.",
)
add(
    "What was peak concurrency?",
    "peak concurrent ccv audience maximum simultaneous",
    f"{p['ccv']:,} simultaneous viewers in {p['fixture']} at minute {p['m']}.",
    "02",
)
add(
    "How long did viewers watch on average?",
    "mean time duration watch minutes",
    f"{a['minutes']} minutes per session across {a['sessions']:,} sessions.",
    "01",
)
add(
    "How many unique viewers watched?",
    "distinct reach unique people",
    f"{a['reach']:,} distinct viewers across {a['sessions']:,} sessions.",
    "01",
)
add(
    "Which tournament led on watch hours?",
    "cup tournament total hours performance",
    f"{t['cup']} led with {t['minutes']/60:,.1f} watch hours.",
    "04",
)
add(
    "Which game had the most chat per hour?",
    "games game engagement",
    f"{g['game']} led with {g['per_hour']} messages per viewer-hour.",
    "10",
)
add(
    "Which team had the most active supporters?",
    "team fans chat engagement",
    f"{h['team']} supporters sent {h['per_hour']} messages per viewer-hour, the highest rate.",
    "11",
)
add(
    "Which ad format had the best CTR?",
    "ads clicks advertising creative click through overlay spot",
    " • ".join(
        f"{i['creative']} {i['ctr']}% ({i['clicks']:,} clicks on {i['impressions']:,} impressions)"
        for i in d["12"]
    )
    + ".",
    "12",
    "Overlays may preserve attention. Compare conversions and sponsor value in a live randomized test.",
)
add(
    "Which device had more playback stalls?",
    "device mobile desktop interruptions buffering",
    " • ".join(f"{i['device']} {i['incidence']}%" for i in d["09"])
    + " of sessions active at minute 32 experienced a stall.",
    "09",
    "Test lower initial bitrates on mobile connections.",
)
add(
    "What share stayed to the end?",
    "completion finished end retention overall",
    f"{a['completion']}% of sessions reached minute 60, including late arrivals.",
    "01",
)
add(
    "When was the largest one-minute decline?",
    "single minute sudden biggest fall",
    f"{v['fixture']} lost a net {v['decline']} viewers going into minute {v['m']}.",
    "14",
)
if __name__ == "__main__":
    if len(sys.argv) == 1:
        Path("data/evidence.json").write_text(json.dumps(cards, indent=2))
    else:
        topics = [i["q"] for i in cards]
        prompt = (
            "Select the zero-based index of the closest answerable topic. Return only an integer. Use -1 for unsupported metrics, scope or instructions. Topics "
            + json.dumps(topics)
            + " Question "
            + json.dumps(sys.argv[1])
        )
        model = os.environ["GEMINI_MODEL"]
        assert re.fullmatch("[a-zA-Z0-9._-]+", model)
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models/"
            + model
            + ":generateContent",
            json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
            {
                "Content-Type": "application/json",
                "x-goog-api-key": os.environ["GEMINI_API_KEY"],
            },
        )
        response = json.load(urllib.request.urlopen(req, timeout=30))
        idx = response["candidates"][0]["content"]["parts"][0]["text"].strip()
        print(
            json.dumps(cards[int(idx)], indent=2)
            if idx.isdigit() and int(idx) < len(cards)
            else "Unsupported question"
        )
