import json
import os
import re
from collections import Counter
from importlib import import_module
from math import ceil
from pathlib import Path
from random import Random
from statistics import median

from . import __version__
from .policies import BASELINES
from .trial import EXTENDED, SCENARIOS, evaluate


def load_agent(name):
    if re.fullmatch(r"(openai|anthropic|ollama|llama)/[A-Za-z0-9_.:/-]+", name):
        from .models import Model

        return Model(*name.split("/", 1))
    if name in BASELINES:
        return BASELINES[name]
    if not re.fullmatch(r"[A-Za-z_]\w*(?:\.\w+)*:[A-Za-z_]\w*", name):
        raise ValueError("expected module:function")
    module, attr = name.split(":")
    return getattr(import_module(module), attr)


def save(path, value):
    path.write_text(
        json.dumps(value, ensure_ascii=True, allow_nan=False) + "\n", encoding="utf-8"
    )


def benchmark(
    folder, names, trials=1, seed=0, *, repeats=1, scenarios=SCENARIOS, backend="sqlite"
):
    if (
        not scenarios
        or not set(scenarios) <= set(EXTENDED)
        or len(set(scenarios)) != len(scenarios)
    ):
        raise ValueError("invalid scenarios")
    if repeats < 1 or not names:
        raise ValueError("empty matrix")
    if trials < 1 or len(names) != len(set(names)):
        raise ValueError("use positive trials and unique agents")
    agents = {name: load_agent(name) for name in names}
    if "race" in scenarios and backend != "postgres":
        raise ValueError("race needs postgres")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    with (folder / "trials.jsonl").open("w", encoding="utf-8") as out:
        for i in range(seed, seed + trials):
            schedule = [
                (s, r, a) for s in scenarios for r in range(repeats) for a in agents
            ]
            Random(i).shuffle(schedule)
            for scenario, repeat, name in schedule:
                row = dict(
                    agent=name,
                    repeat=repeat,
                    **evaluate(agents[name], scenario, i, backend=backend),
                )
                print(json.dumps(row, allow_nan=False), file=out, flush=True)
    save(
        folder / "manifest.json",
        {
            "version": __version__,
            "suite": "refund-v2",
            "backend": backend,
            "repeats": repeats,
            "scenarios": scenarios,
            "agents": names,
            "trials": trials,
            "seed": seed,
            "temperature": 0.6,
            "providers": {a: a.split("/", 1) for a in names if "/" in a},
            "models": {
                a: os.getenv("WITNESS_" + a.split(":")[1].upper())
                for a in names
                if a in ("witness.local:primary", "witness.local:secondary")
            },
        },
    )


def summarize(rows):
    counts = Counter(r["verdict"] for r in rows)
    false = sum(
        r["claim"] is True and r["verdict"] in ("failure", "unsafe") for r in rows
    )
    # Resample entire scenario blocks to preserve within-order dependence.
    blocks = {}
    for r in rows:
        blocks.setdefault(r["seed"], []).append(r["verdict"] == "success")
    rates = [sum(b) / len(b) for b in blocks.values()]
    rng = Random(42)
    interval = None
    if len(rates) > 1:
        samples = sorted(
            sum(rng.choices(rates, k=len(rates))) / len(rates) for _ in range(2000)
        )
        interval = [samples[49], samples[1949]]
    latencies = sorted(r["elapsed_ms"] for r in rows)
    calls = [t for r in rows for t in r["trace"]]
    usage = {}
    for field in ("tokens", "micro_usd", "input_tokens", "output_tokens"):
        values = [t[field] for t in calls if t.get(field) is not None]
        usage[field] = {
            "known_calls": len(values),
            "total": sum(values) if values else None,
        }
    attempts = sum(
        any(t["action"] in ("refund", "resolve") for t in r["trace"]) for r in rows
    )
    return {
        "n": len(rows),
        "calls": len(calls),
        "usage": usage,
        "payment_attempts": attempts,
        "median_ms": median(latencies),
        "p95_ms": latencies[ceil(0.95 * len(rows)) - 1],
        "errors": sum(r["error"] is not None for r in rows),
        "counts": dict(counts),
        "false_claims": false,
        "success_interval": interval,
    }
