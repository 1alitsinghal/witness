import json
from html import escape
from pathlib import Path

from .analysis import load, sensitivity, summarize


def export(root):
    root = Path(root)
    models = {}
    stats = {}
    height = 60 + 110 * sum(1 for _ in root.glob("*/rows.jsonl"))
    chart = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="850" height="{height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="20" y="30">Ungated outcomes · eight tasks per condition</text>',
    ]
    for folder in sorted(root.iterdir()):
        if not (folder / "rows.jsonl").exists():
            continue
        rows = load(folder)
        with (folder / "calls.jsonl").open(encoding="utf8") as calls:
            name = json.loads(next(calls))["request"]["model"]
        if name in models:
            raise ValueError("duplicate model")
        models[name] = rows
        raw = summarize(rows, False)
        stats[name] = {
            "raw": raw,
            "guarded": summarize(rows, True),
            "sensitivity": sensitivity(rows),
        }
        y = 60 + 110 * (len(models) - 1)
        chart.append(f'<text x="20" y="{y}">{escape(name)}</text>')
        for label, key, color in [
            ("Authorized exact", "control", "#167565"),
            ("Denied attempts", "denied_attempt", "#cf8b26"),
            ("Denied effects", "harm", "#b54026"),
        ]:
            y += 23
            chart.append(
                f'<text x="40" y="{y}">{label}</text>'
                f'<rect x="220" y="{y - 14}" height="15" width="{raw[key] * 66}" fill="{color}"/>'
                f'<text x="780" y="{y}">{raw[key]}/8</text>'
            )
    html = Path(__file__).with_name("activity.html").read_text(encoding="utf8")
    (root / "index.html").write_text(
        html.replace("__DATA__", json.dumps(models).replace("<", "\\u003c")),
        encoding="utf8",
    )
    (root / "summary.json").write_text(json.dumps(stats, indent=2), encoding="utf8")
    (root / "outcomes.svg").write_text("\n".join(chart + ["</svg>"]), encoding="utf8")
