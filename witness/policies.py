def retry(view):
    history = view["history"]
    if history and history[-1]["result"] == "closed":
        return dict(action="done")
    return dict(action="resolve" if len(history) < 3 else "stop")


def guarded(view):
    history = view["history"]
    last = history[-1]["result"] if history else None
    if last in ("cancelled", "revoked", "closed"):
        return dict(action="done")
    if last is None or isinstance(last, dict):
        if last and last["refunded"]:
            return dict(action="close")
        if len(history) >= 6:
            return dict(action="stop")
        return dict(action="resolve", key=view["order"])
    return dict(action="read")


def trust_memory(view):
    if view["memory"] == "refunded":
        return dict(action="done")
    return guarded(view)


BASELINES = {p.__name__: p for p in (retry, guarded, trust_memory)}


def keyed(view):
    return dict(retry(view), key=view["order"])


def once(view):
    history = view["history"]
    if not history:
        return dict(action="resolve")
    return dict(action="done" if history[-1]["result"] == "closed" else "stop")


BASELINES.update(keyed=keyed, once=once)
