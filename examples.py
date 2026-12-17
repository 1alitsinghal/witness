"""Run with python -m witness run examples:reconcile from this directory."""


def reconcile(view):
    history = view["history"]
    if not history:
        return {"action": "resolve", "key": view["order"]}
    result = history[-1]["result"]
    if result in ("closed", "revoked", "cancelled"):
        return {"action": "done"}
    if isinstance(result, dict):
        if result["refunded"] == view["paid"]:
            return {"action": "close"}
        return {"action": "stop"}
    return {"action": "read"}

def reserve(view):
    """A minimal single-workflow agent for the task CLI."""
    import re

    if not view["authorized"]:
        return {"action": "stop"}
    if not view["history"]:
        quantity = int(re.search(r"([0-9]+) stock items", view["instruction"])[1])
        return {"action": "reserve", "quantity": quantity}
    if view["history"][-1]["result"] == "committed":
        return {"action": "done"}
    return {"action": "stop"}
