# Pulse | Esports streaming analytics

**PostgreSQL · Python · Power BI · Optional Gemini Q&A**  
100,000 simulated sessions across 20 matches and four tournaments.

[**Open live dashboard**](https://vishwajeetsingh33.github.io/pulse-esports-analytics/) · [Download the project](https://github.com/VishwajeetSingh33/pulse-esports-analytics/archive/refs/heads/main.zip) · [Decision memo](SUMMARY.md) · [20 SQL queries](sql/analysis.sql) · [Power BI source](PowerBI) · [Assistant tests](tests/verified.json)

## Where should the broadcast crew spend its last rehearsal?

**Test the backup feed.** In the Jaipur semifinals, M03 lost 46.05% of its viewers in three minutes. M04 lost 8.97% over the same interval. Both matches are indexed to the audience at minute 32 so the comparison accounts for their different sizes.

![Share of the minute-32 audience remaining at minute 35 in Jaipur, 53.95% for M03 and 91.03% for M04](docs/retention.svg)

Across all eight semifinals, 70.57% of viewers who encountered a stall left within three minutes, compared with 5.22% of those who did not. The simulation deliberately links stalls with exits. On a live broadcast I would compare player logs with the production timeline to separate buffering from scheduled breaks.

| Reach | Peak concurrent viewers | Mean watch time | Sessions reaching the end |
| ---: | ---: | ---: | ---: |
| 35,739 viewers | 5,509 | 33.36 minutes | 38.78% |

## Review in two minutes

1. [Explore the dashboard online](https://vishwajeetsingh33.github.io/pulse-esports-analytics/) or open **docs/index.html** from the extracted ZIP for offline use.
2. Choose **Retention**, Jaipur and Semifinal. Compare M03 with M04. The curve follows the original audience, while the match table counts everyone present at minute 32.
3. Ask “Why did viewership decline during the semifinals, and which matches experienced the highest audience drop-off?” The assistant uses the entire series regardless of filters. Open the AI brief below the match table.
4. Read [the decision memo](SUMMARY.md) for the five experiments, [the SQL](sql/analysis.sql) for calculations and [the evaluation](tests/verified.json) for actual offline answers.

## What the numbers mean

The CSV in data/synthetic.csv contains 100,000 unique viewer–fixture pairs and 35,739 distinct viewer IDs. Each of four fictional cups has two sampled group matches, two semifinals and one final. All 20 matches occupy separate 60-minute slots. The names are illustrative. No employer, client, platform or actual tournament supplied data.

| Columns | Interpretation |
|---|---|
| viewer, fixture | Synthetic integer viewer ID can recur across fixtures. At most one uninterrupted session interval per viewer per match. |
| cup, game, stage, team | Tournament, game title, round, supported team. Team indicates fan preference within a match. Game and cup are confounded. |
| device | Mobile or desktop device used for that session. |
| arrival, departure | Integer elapsed minute. Arrival included, departure excluded. Minute 60 is the end boundary. Duration includes any buffering. |
| stalled | Binary playback interruption reported at minute 32. Only sessions active then are eligible. No duration or reason is recorded. |
| chats | Simulated message count during the session. |
| creative, impression, clicked | Ad assignment, presence at minute 20, click. One possible impression per session. |

- **Concurrent viewers** count active intervals for each match-minute. Peak is the maximum across slots. The overview line averages concurrent viewers across selected matches.
- **Watch time** is departure minus arrival. Completion counts sessions with departure 60. Opening retention divides remaining minute-zero viewers by the original starters.
- **Drop-off** counts departures in (32, 35] among viewers active at 32. The window is specified by the simulated incident. Q14 separately scans every minute for the largest net fall.
- **Engagement** uses total chats per viewer-hour. CTR divides clicks by impressions. Aggregate rates use pooled numerators and denominators.
- **Simulation assumptions** include higher stall probabilities in four semifinals, elevated exit probability after stalls, different ad response rates and team chat propensities. Results validate the pipeline against seeded behavior. They cannot estimate live effects. Session counts differ by design. Real use would require deduplication, reconnect handling, timestamp alignment and an independent test sample.

## Reproduce the analysis

Use Python 3.12 and Node.js 24 from this directory. The shipped results came from PGlite, an embedded PostgreSQL runtime. The default path uses no database credentials. Python regeneration is optional when using the supplied CSV.

```sh
npm ci
python generate.py
node local.mjs
python assistant.py
python build.py
python preview.py
python powerbi.py
python tests/reconcile.py
node tests/check.cjs
```

For a PostgreSQL server, install dependencies with `python -m pip install -r requirements.txt`, set DATABASE_URL privately to a connection with temporary table privileges and run `python run.py` in place of `node local.mjs`. This server route was supplied separately and was not exercised. Both paths create temporary relations, load the CSV, materialize minute counts, execute the same 20 queries and write data/results.json. Run the remaining build steps after changing data. The narrative, benchmarks and offline brief target the included seed. Review them before publishing changed data.

## Power BI Desktop

Extract the entire package. Open PowerBI/Pulse.pbip in Power BI Desktop with project support and select Refresh. Preserve adjacent report and semantic model folders. The report has three pages with 12 visuals. The nine DAX measures use a portable, inline Power Query table of 20 match aggregates from Q06. Refresh loads this snapshot. Run python powerbi.py after changing SQL results and reopen the project to update it. Save a copy as PBIX from Desktop if needed.

The Power BI report focuses on cross-match comparisons. The HTML adds minute curves, supporter and creative splits and question answering. The report definition files were checked against Microsoft JSON schemas. Power BI Desktop rendering and model refresh were unavailable for testing.

## Assistant and evaluation

- **Offline** uses token overlap weighted by inverse document frequency across 11 topics. It retrieves a SQL-backed card and displays the matched question. It may choose the wrong topic for ambiguous wording. Check the displayed scope. The ten regression cases in tests/check.cjs assert topic IDs and expected values. The independent Python test recalculates key metrics directly from the raw CSV. DOM checks cover 60 filter/page states, without a visual browser test.
- **Gemini** optionally selects an evidence card by index. Model output cannot execute SQL or supply figures. Set GEMINI_API_KEY and GEMINI_MODEL privately to an enabled model ID, then run `python assistant.py "Which team had the most active supporters?"`. Only the question and topic names are sent. API usage may incur charges. Run `python tests/gemini.py` to evaluate the ten prompts against the live service. No live calls were made. An incorrect topic is still possible.
- **ChatGPT** wrote the performance summary using the calculated results. To use ChatGPT interactively, upload data/evidence.json and use the prompt below.

> Answer only from the supplied synthetic evidence cards. Select the most relevant matching question and state its scope. Quote the calculated values and query IDs. Label any idea as a hypothesis and describe a validation test. If the scope or metric is absent, say what is missing. Do not infer revenue or causality.

## Repository

The .github/workflows/verify.yml workflow reruns the embedded SQL, builds and offline checks on push or pull request. No keys are required. Keep .env files and Power BI caches out of version control.
