"""Create a portable, refreshable Power BI snapshot from SQL outputs."""

from pathlib import Path
import json

data = json.load(open("data/results.json"))
base = Path("PowerBI")
root = "https://developer.microsoft.com/json-schemas/fabric/item/"


def save(name, obj, schema=None):
    p = base / name
    p.parent.mkdir(exist_ok=True, parents=True)
    if schema:
        obj = {"$schema": root + schema + "/schema.json", **obj}
    p.write_text(json.dumps(obj, indent=2))


save(
    "Pulse.pbip",
    dict(
        version="1.0",
        artifacts=[{"report": {"path": "Pulse.Report"}}],
        settings={"enableAutoRecovery": True},
    ),
)
save(
    "Pulse.Report/definition.pbir",
    dict(
        version="4.0", datasetReference={"byPath": {"path": "../Pulse.SemanticModel"}}
    ),
    "report/definitionProperties/2.0.0",
)
save("Pulse.SemanticModel/definition.pbism", dict(version="1.0", settings={}))
rows = data["06"]
measures = {
    "Peak CCV": "MAX(Matches[peak])",
    "Watch hours": "SUM(Matches[minutes])/60",
    "Mean minutes": "DIVIDE(SUM(Matches[minutes]),SUM(Matches[sessions]))",
    "Completion %": "DIVIDE(SUM(Matches[finishes]),SUM(Matches[sessions]))",
    "Loss %": "DIVIDE(SUM(Matches[lost]),SUM(Matches[eligible]))",
    "Stalled %": "DIVIDE(SUM(Matches[stalls]),SUM(Matches[eligible]))",
    "Chats per hour": "DIVIDE(SUM(Matches[chats]),[Watch hours])",
    "CTR %": "DIVIDE(SUM(Matches[clicks]),SUM(Matches[impressions]))",
    "Ad views": "SUM(Matches[impressions])",
}
fields = list(rows[0])
m = (
    "#table(type table ["
    + ", ".join(
        k + " = " + ("text" if isinstance(v, str) else "Int64.Type")
        for k, v in rows[0].items()
    )
    + "], {"
    + ",".join("{" + ",".join(json.dumps(r[k]) for k in fields) + "}" for r in rows)
    + "})"
)
table = dict(
    name="Matches",
    columns=[
        dict(
            name=k, sourceColumn=k, dataType="string" if isinstance(v, str) else "int64"
        )
        for k, v in rows[0].items()
    ],
    measures=[
        dict(
            name=k,
            expression=v,
            formatString=(
                "0.00%"
                if "%" in k
                else "#,0" if k in ["Ad views", "Peak CCV"] else "#,0.00"
            ),
        )
        for k, v in measures.items()
    ],
    partitions=[
        dict(name="Matches", mode="import", source=dict(type="m", expression=m))
    ],
)
save(
    "Pulse.SemanticModel/model.bim",
    dict(
        name="Pulse",
        compatibilityLevel=1600,
        model=dict(culture="en-US", tables=[table]),
    ),
)


def report(file, obj, kind):
    save("Pulse.Report/definition/" + file + ".json", obj, "report/definition/" + kind)


report("report", dict(themeCollection={}), "report/2.0.0")
pages = [
    (
        "Overview",
        [
            ("cup", "Watch hours"),
            ("stage", "Mean minutes"),
            ("fixture", "Peak CCV"),
            ("cup", "Completion %"),
        ],
    ),
    (
        "Retention",
        [
            ("fixture", "Loss %"),
            ("fixture", "Stalled %"),
            ("stage", "Completion %"),
            ("stage", "Loss %"),
        ],
    ),
    (
        "Engagement",
        [
            ("game", "Chats per hour"),
            ("cup", "CTR %"),
            ("stage", "Ad views"),
            ("stage", "Chats per hour"),
        ],
    ),
]
ids = [f"{i+1:020x}" for i in range(3)]
report("pages/pages", dict(pageOrder=ids, activePageName=ids[0]), "pagesMetadata/1.0.0")


def projection(name, kind):
    return {
        "projections": [
            {
                "field": {
                    kind: {
                        "Expression": {"SourceRef": {"Entity": "Matches"}},
                        "Property": name,
                    }
                },
                "queryRef": "Matches." + name,
            }
        ]
    }


for i, (title, plots) in enumerate(pages):
    page = "pages/" + ids[i] + "/"
    report(
        page + "page",
        dict(
            name=ids[i],
            displayName=title + " | Synthetic",
            displayOption="FitToPage",
            width=1280,
            height=800,
        ),
        "page/2.0.0",
    )
    for j, (cat, measure) in enumerate(plots):
        name = f"{(i+1)*100+j:020x}"
        query = dict(
            queryState=dict(
                Category=projection(cat, "Column"), Y=projection(measure, "Measure")
            )
        )
        title_obj = {
            "title": [
                {
                    "properties": {
                        "show": {"expr": {"Literal": {"Value": "true"}}},
                        "text": {
                            "expr": {
                                "Literal": {"Value": "'" + measure + " by " + cat + "'"}
                            }
                        },
                    }
                }
            ]
        }
        visual = dict(
            visualType=(
                "clusteredBarChart" if cat == "fixture" else "clusteredColumnChart"
            ),
            query=query,
            visualContainerObjects=title_obj,
        )
        report(
            page + "visuals/" + name + "/visual",
            dict(
                name=name,
                position=dict(
                    x=15 + 630 * (j % 2),
                    y=15 + 390 * (j // 2),
                    width=618,
                    height=375,
                    z=j,
                    tabOrder=j,
                ),
                visual=visual,
            ),
            "visualContainer/2.1.0",
        )
