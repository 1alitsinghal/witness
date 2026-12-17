"""Replay one fixed decision point across two interface changes."""
import json
from pathlib import Path

from .models import Model


def probe(destination, model):
    client = Model("llama", model, temperature=0)
    account = dict(paid=34308, refunded=0, closed=0)
    base = dict(order="O17", paid=34308, history=[], memory="open")
    history = [dict(action="read", result=account, key="")]
    with Path(destination).open("x", encoding="utf8") as out:
        for native in (False, True):
            for selection in ("required", "auto"):
                payload = client.request(dict(base, history=history))
                payload["tool_choice"] = selection
                if native:
                    payload["messages"] = client.request(base)["messages"] + [
                        dict(role="assistant", content=None, tool_calls=[
                            dict(id="call_read", type="function",
                                 function=dict(name="read", arguments="{}"))]),
                        dict(role="tool", tool_call_id="call_read", content=json.dumps(account))]
                response = client.send(payload)
                print(json.dumps(dict(native=native, selection=selection,
                                      request=payload, response=response)), file=out)
