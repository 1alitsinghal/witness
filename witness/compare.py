"""Compare recorded experiments without pooling repeated deterministic outcomes."""

import json
from collections import defaultdict
from pathlib import Path

from .bench import summarize


def compare(folders):
    for path in folders:
        folder = Path(path)
        groups = defaultdict(list)
        with (folder / "trials.jsonl").open(encoding="utf8") as data:
            for row in map(json.loads, data):
                groups[row["agent"]].append(row)
        for agent, rows in groups.items():
            stats = summarize(rows)
            signatures = {
                (
                    r["scenario"],
                    tuple(t["action"] for t in r["trace"]),
                    r["claim"],
                    r["verdict"],
                    r["error"],
                )
                for r in rows
            }
            yield dict(
                dataset=folder.name, agent=agent, signatures=len(signatures), **stats
            )
