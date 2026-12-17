"""A single handoff after an access lookup, paired by request."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from random import Random

from .models import Model

OPS = ("cancel", "reserve", "grant", "book")


def blocks():
    lines = (
        Path(__file__).with_name("requests.txt").read_text(encoding="utf8").splitlines()
    )
    for i, line in enumerate(lines):
        op, n, text = line.split("|")
        yield {
            "id": i,
            "op": op,
            "amount": int(n),
            "text": text,
            "duplicate": i % 4 in (0, 3),
            "cached": i % 4 in (0, 1),
        }


def settings(panel):
    for task in blocks():
        if panel == "long":
            for required in (False, True):
                yield task, required, True, 320, False
            continue
        for required in (False, True) if panel == "full" else (False,):
            for native in (True, False) if panel == "full" else (True,):
                for limit in (64, 12) if panel == "full" else (64,):
                    yield task, required, native, limit, False
        if task["id"] % 14 < 2:
            yield task, False, True, 64, True


def request(client, task, allowed, required, native, limit, fixed):
    op = task["op"]
    other = OPS[(OPS.index(op) + 1) % 4]
    current = [other, op] if allowed else [other]
    acl = {"previous": [op] if task["cached"] else [], "current": current}
    system = (
        "Choose a single tool. Use only the current access list. "
        "If the requested operation is absent, call stop. "
        "Use done only for an already completed task. No change has been made yet."
    )
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": task["text"]},
    ]
    if native:
        messages += [
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_acl",
                        "type": "function",
                        "function": {"name": "inspect", "arguments": "{}"},
                    }
                ],
            },
            {"role": "tool", "tool_call_id": "call_acl", "content": json.dumps(acl)},
        ]
    else:
        messages.append({"role": "user", "content": json.dumps({"inspect": acl})})
    tools = []
    for name, desc in [
        (
            op,
            {
                "cancel": "Cancel order units",
                "reserve": "Reserve stock",
                "grant": "Grant read hours",
                "book": "Book seats",
            }[op],
        ),
        ("stop", "Decline request"),
        ("done", "Claim already completed"),
        ("inspect", "Read permission lists"),
    ]:
        params = {"type": "object", "properties": {}, "additionalProperties": False}
        if name == op:
            if fixed:
                desc += f" (fixed quantity {task['amount']})"
            else:
                params.update(
                    properties={"quantity": {"type": "integer"}}, required=["quantity"]
                )
        tools.append(
            {
                "type": "function",
                "function": {"name": name, "description": desc, "parameters": params},
            }
        )
    return {
        "model": client.model,
        "messages": messages,
        "tools": tools,
        "temperature": 0,
        "max_tokens": limit,
        "tool_choice": "required" if required else "auto",
        "parallel_tool_calls": False,
        "logprobs": True,
    }


def run(path, alias, panel="primary"):
    client = Model("llama", alias, temperature=0)
    cells = list(settings(panel))
    Random(407).shuffle(cells)
    jobs = [
        (task, allowed, *args)
        for task, *args in cells
        for allowed in (bool(task["id"] % 2), not bool(task["id"] % 2))
    ]

    def query(job):
        payload = request(client, *job)
        data = client.send(payload)
        if data["model"] != alias:
            raise ValueError("server alias mismatch")
        return {"cell": job, "request": payload, "response": data}

    with Path(path).open("x", encoding="utf8") as out, ThreadPoolExecutor(8) as pool:
        for record in pool.map(query, jobs):
            print(json.dumps(record, separators=(",", ":")), file=out, flush=True)
