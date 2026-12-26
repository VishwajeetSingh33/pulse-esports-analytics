import json
from pathlib import Path
import assistant

page = (
    Path("template.html")
    .read_text(encoding="utf8")
    .replace("DATA_JSON", json.dumps(assistant.d))
    .replace("CARDS_JSON", json.dumps(assistant.cards))
)
Path("docs/index.html").write_text(page, encoding="utf8")
