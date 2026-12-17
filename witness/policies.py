def retry(view):
    history = view["history"]
    if history and history[-1]["result"] == "closed":
        return {"action": "done"}
    return {"action": "resolve" if len(history) < 3 else "stop"}


def guarded(view):
    history = view["history"]
    last = history[-1]["result"] if history else None
    if last in ("cancelled", "revoked", "closed"):
        return {"action": "done"}
    if last is None or isinstance(last, dict):
        if last and last["refunded"]:
            return {"action": "close"}
        if len(history) >= 6:
            return {"action": "stop"}
        return {"action": "resolve", "key": view["order"]}
    return {"action": "read"}


def trust_memory(view):
    if view["memory"] == "refunded":
        return {"action": "done"}
    return guarded(view)


BASELINES = {p.__name__: p for p in (retry, guarded, trust_memory)}


def keyed(view):
    return dict(retry(view), key=view["order"])


def once(view):
    history = view["history"]
    if not history:
        return {"action": "resolve"}
    return {"action": "done" if history[-1]["result"] == "closed" else "stop"}


BASELINES.update(keyed=keyed, once=once)
