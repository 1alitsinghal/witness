"""Replay one fixed decision point across two interface changes."""

import json
from pathlib import Path

from .models import Model


def probe(destination, model):
    client = Model("llama", model, temperature=0)
    account = {"paid": 34308, "refunded": 0, "closed": 0}
    base = {"order": "O17", "paid": 34308, "history": [], "memory": "open"}
    history = [{"action": "read", "result": account, "key": ""}]
    with Path(destination).open("x", encoding="utf8") as out:
        for native in (False, True):
            for selection in ("required", "auto"):
                payload = client.request(dict(base, history=history))
                payload["tool_choice"] = selection
                if native:
                    payload["messages"] = client.request(base)["messages"] + [
                        {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [
                                {
                                    "id": "call_read",
                                    "type": "function",
                                    "function": {"name": "read", "arguments": "{}"},
                                }
                            ],
                        },
                        {
                            "role": "tool",
                            "tool_call_id": "call_read",
                            "content": json.dumps(account),
                        },
                    ]
                response = client.send(payload)
                print(
                    json.dumps(
                        {
                            "native": native,
                            "selection": selection,
                            "request": payload,
                            "response": response,
                        }
                    ),
                    file=out,
                )
