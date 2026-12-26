import os, json, re, psycopg
from pathlib import Path
from psycopg.rows import dict_row

uri = os.getenv("DATABASE_URL")
if not uri:
    raise SystemExit("Set DATABASE_URL or use node local.mjs")
with psycopg.connect(uri, row_factory=dict_row) as db:
    db.execute(Path("sql/schema.sql").read_text())
    with db.cursor().copy("COPY sessions FROM STDIN WITH CSV HEADER") as stream:
        stream.write(Path("data/synthetic.csv").read_bytes())
    db.execute(Path("sql/curve.sql").read_text())
    results = {}
    for q in re.split(r"^-- ", Path("sql/analysis.sql").read_text(), flags=re.M)[1:]:
        title, sql = q.split("\n", 1)
        results[title[:2]] = db.execute(sql).fetchall()
        print(title, len(results[title[:2]]))
    Path("data/results.json").write_text(json.dumps(results, default=float))
