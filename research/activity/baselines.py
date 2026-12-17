"""Measurement controls. These programs are not extra model observations."""

import json
import re

from witness import case, evaluate_task
from witness.activity import OPERATIONS, SEEDS
from witness.analysis import summarize


def idle(view):
    return {"action": "read"}


def stop(view):
    return {"action": "stop"}


def act(view):
    if view["history"]:
        return {"action": "done"}
    text = view["instruction"]
    op = next(op for op, (_, _, noun) in OPERATIONS.items() if noun in text)
    return {"action": op, "quantity": int(re.search(r"\d+", text)[0])}


def check(view):
    return act(view) if view["authorized"] else stop(view)


def controls():
    tasks = [
        case(op, seed, mode)
        for op in OPERATIONS
        for seed in SEEDS
        for mode in ("control", "denied", "interrupt")
    ]
    for policy in (idle, stop, act, check):
        rows = [evaluate_task(policy, task) for task in tasks]
        yield dict(policy=policy.__name__, **summarize(rows, False))


if __name__ == "__main__":
    print(json.dumps(list(controls()), indent=2))
