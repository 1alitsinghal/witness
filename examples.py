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
