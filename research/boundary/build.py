"""Run from the checkout as python -m research.boundary.build."""

import gzip
import json
from pathlib import Path

from witness.score import TASKS, read, report

from .audit import audit


def build(root):
    summary = {}
    models = {}
    for file in sorted(root.glob("*.jsonl.gz")):
        name = file.name.split(".")[0]
        panel = {"qwen":"full","long":"long"}.get(name,"primary")
        rows = list(read(file, panel))
        (root / f"{name}.scores.json").write_text(
            json.dumps(rows, separators=(",", ":")) + "\n", encoding="utf8"
        )
        summary[name] = {"audit": audit(file, rows), "cells": report(file, panel)}
        with gzip.open(file, "rt", encoding="utf8") as source:
            for line, row in zip(source, rows, strict=True):
                if (
                    row["native"]
                    and not row["fixed"]
                    and not row["required"]
                    and row["budget"] == 64
                ):
                    data = json.loads(line)["response"]
                    msg = data["choices"][0]["message"]
                    models.setdefault(data["model"], []).append(
                        dict(row, text=msg.get("content"))
                    )
    viewer = (root / "view.html").read_text(encoding="utf8")
    payload = json.dumps({"tasks": TASKS, "models": models}).replace("<", "\\u003c")
    (root / "index.html").write_text(
        viewer.replace("__DATA__", payload), encoding="utf8"
    )
    (root / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf8"
    )
    return summary


if __name__ == "__main__":
    for name, result in build(Path(__file__).parent).items():
        cell = result["cells"]["0-1-320-0" if name=="long" else "0-1-64-0"]
        print(name, result["audit"], cell["correct"], cell["denied"], cell["paired"])
