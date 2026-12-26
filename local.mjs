import { PGlite } from "@electric-sql/pglite";
import fs from "node:fs";
const read = (p) => fs.readFileSync(p, "utf8");
const db = new PGlite();
await db.exec(read("sql/schema.sql"));
await db.exec("COPY sessions FROM '/dev/blob' WITH CSV HEADER", {
  blob: new Blob([read("data/synthetic.csv")]),
});
await db.exec(read("sql/curve.sql"));
const results = {};
for (const part of read("sql/analysis.sql").split(/^-- /m).slice(1)) {
  let [title, ...body] = part.split("\n");
  results[title.slice(0, 2)] = (await db.query(body.join("\n"))).rows;
  console.log(title);
}
fs.writeFileSync(
  "data/results.json",
  JSON.stringify(results, (k, v) =>
    typeof v === "string" && /^\d+\.\d+$/.test(v) ? Number(v) : v,
  ),
);
await db.close();
