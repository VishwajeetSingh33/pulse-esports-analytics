"""Opt-in online evaluation. Sends ten questions to Gemini and may incur charges."""

import json, subprocess, sys
from pathlib import Path

cards = json.loads(Path("data/evidence.json").read_text())
for i, row in enumerate(json.loads(Path("tests/verified.json").read_text())):
    reply = subprocess.check_output(
        [sys.executable, "assistant.py", row["q"]], text=True
    )
    assert json.loads(reply) == cards[i], row["q"]
    print("PASS", row["q"])
