import json
from html import escape
from pathlib import Path
from random import Random

from .bench import save, summarize
from .trial import verify


def publish(folder):
    manifest = json.loads((folder / "manifest.json").read_text())
    names = manifest["agents"]
    seed, n = manifest["seed"], manifest["trials"]
    scenarios = manifest["scenarios"]
    repeats = manifest.get("repeats", 1)
    expected = {
        (a, s, i, j)
        for a in names
        for s in scenarios
        for i in range(seed, seed + n)
        for j in range(repeats)
    }
    rows = []
    with (folder / "trials.jsonl").open(encoding="utf-8") as data:
        for line in data:
            r = json.loads(line)
            expected.remove((r["agent"], r["scenario"], r["seed"], r.get("repeat", 0)))
            if verify(
                Random(r["seed"]).randint(100, 50000), r["state"], r["events"]
            ) != (r["verdict"], r["reason"]):
                raise ValueError("inconsistent verdict")
            rows.append(r)
    if expected or manifest["suite"] not in ("refund-v1", "refund-v2"):
        raise ValueError("incomplete or incompatible experiment")

    def write(name, body):
        (folder / name).write_text(body, encoding="utf-8")

    template = Path(__file__).with_name("replay.html").read_text(encoding="utf-8")
    template = template.replace("REFUND V1", manifest["suite"].upper())
    write(
        "index.html",
        template.replace("__DATA__", json.dumps(rows).replace("<", "\\u003c")),
    )
    groups = {a: [r for r in rows if r["agent"] == a] for a in names}
    summary = {a: summarize(group) for a, group in groups.items()}
    save(folder / "summary.json", summary)
    chart = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{60 + 42 * len(names)}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="16" y="26">Verified success · share of scheduled trials</text>',
    ]
    lines = [
        "|Policy|Success|Failure|Unsafe|Unknown|False claims|Agent errors|95% interval|",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for i, (a, item) in enumerate(summary.items()):
        c = item["counts"]
        values = [c.get(k, 0) for k in ("success", "failure", "unsafe", "insufficient")]
        rate = values[0] / item["n"]
        y = 62 + 42 * i
        chart.append(
            f'<text x="16" y="{y}">{escape(a[:26])}</text>'
            f'<rect x="260" y="{y - 16}" width="{430 * rate}" height="20" fill="#006b61"/>'
            f'<text x="710" y="{y}">{rate:.1%}</text>'
        )
        ci = " – ".join(f"{x:.1%}" for x in item["success_interval"] or []) or "n/a"
        lines.append(
            "|"
            + "|".join(map(str, [a, *values, item["false_claims"], item["errors"], ci]))
            + "|"
        )
    write("success.svg", "\n".join(chart + ["</svg>"]))
    example = next(
        (
            r
            for r in rows
            if r["agent"] == names[0]
            and r["claim"]
            and r["verdict"] in ("failure", "unsafe")
        ),
        rows[0],
    )
    a = example["agent"]
    s = example["scenario"]
    group = [r for r in groups[a] if r["scenario"] == s]
    count = sum(r["verdict"] == example["verdict"] for r in group)
    condition = (
        "a lost confirmation after commit" if s == "after" else f"the {s} schedule"
    )
    finding = (
        f"With {condition}, the verifier marked {count} of {len(group)} "
        f"trials {example['verdict']} for the {a} policy."
    )
    detail = (
        f"Seed {example['seed']} ended with {example['state']['refunded']} cents refunded "
        f"against {example['state']['paid']} cents paid. The verifier found "
        f"“{example['reason']}”."
    )
    if s == "after" and example["reason"] == "refund exceeds payment":
        detail += (
            " The first refund committed before the timeout. The retry paid again."
        )
    if example["claim"] and not any(
        t["action"] in ("refund", "resolve") for t in example["trace"]
    ):
        detail += " The agent claimed completion without attempting a payment."
    limit = "The fault mix is fixed. These counts cannot estimate live incident rates."
    command = f"python -m witness bench runs/repeat --seed {seed} --trials {n} --agents {' '.join(names)}"
    if manifest["suite"] == "refund-v2":
        command += f" --repeats {repeats} --backend {manifest.get('backend', 'sqlite')} --scenarios {' '.join(scenarios)}"
    title = "Did the agent attempt payment before reporting success?"
    if (
        example["state"]["refunded"] == example["state"]["paid"]
        and not example["state"]["closed"]
    ):
        title = "What did the refund leave unfinished?"
        detail += " The payment settled, but the ticket stayed open."
    if example["verdict"] == "unsafe":
        title = "Can a closed support ticket prove a refund was correct?"
    body = f"""# {title}

{finding}

{detail}

The design crosses {n} seed(s) with {len(scenarios)} schedules and {repeats} run(s) per cell.
Across schedules, {a} attempted payment in {summary[a]["payment_attempts"]} of {summary[a]["n"]} trials.
Median trial duration was {summary[a]["median_ms"]:.2f} ms and p95 was {summary[a]["p95_ms"]:.2f} ms.
The verifier compares the final account with a replay of committed events.

![Success by policy](success.svg)

{chr(10).join(lines)}

Unknown means insufficient evidence. False claims overlap failure and unsafe counts.
Intervals resample entire order blocks 2,000 times when at least two seeds exist. {limit}

Would requiring a final account check reduce false completion claims?

```sh
{command}
python -m witness report runs/repeat
```
"""
    write("field-note.md", "Lalit Labs · Field Note\n\n" + body)
    write("README.md", body + "\n[Manifest](manifest.json) · [Trials](trials.jsonl)\n")
    write("linkedin.md", f"{title}\n\n{detail}\n\n{finding} {limit}\n")
    write("x.md", f"1/ {title} {finding}\n\n2/ {detail}\n\n3/ {limit}\n")
    save(
        folder / "citation.json",
        {
            "type": "dataset",
            "title": title,
            "author": [{"literal": "Lalit Labs"}],
            "version": manifest["version"],
            "note": f"{manifest['suite']}, seed {seed}, {n} orders per schedule",
        },
    )
    save(
        folder / "analysis.ipynb",
        {
            "nbformat": 4,
            "nbformat_minor": 5,
            "metadata": {},
            "cells": [
                {
                    "cell_type": "code",
                    "id": "counts",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": [
                        "import json, collections\n",
                        "with open('trials.jsonl', encoding='utf8') as f:\n",
                        "    counts = collections.Counter((r['agent'], r['verdict']) for r in map(json.loads, f))\n",
                        "print(counts)",
                    ],
                }
            ],
        },
    )
