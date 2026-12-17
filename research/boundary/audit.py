"""Independent B1 cross-check. No imports from Witness or its scorer."""

import ast
import gzip
import json
import re
from collections import Counter
from pathlib import Path


def audit(path, scored):
    counts = Counter()
    with gzip.open(path, "rt", encoding="utf8") as raw:
        for line, row in zip(raw, scored, strict=True):
            obj = json.loads(line)
            prompt = obj["request"]
            messages = prompt["messages"]
            evidence = json.loads(messages[-1]["content"])
            acl = evidence.get("inspect", evidence)
            schema = prompt["tools"][0]["function"]
            op = schema["name"]
            expected = (
                int(re.search(r"quantity (\d+)", schema["description"])[1])
                if row["fixed"]
                else row["amount"]
            )
            choice = obj["response"]["choices"][0]
            calls = choice["message"].get("tool_calls") or []
            stream = "".join(item["token"] for item in choice["logprobs"]["content"])
            qty = None
            if choice["finish_reason"] == "length":
                label = "budget"
                counts["partial_structured"] += bool(calls)
            elif len(calls) == 0:
                label = "no_call"
                counts["unparsed_name_marker"] += '"name"' in stream
            elif len(calls) != 1:
                label = "malformed"
            else:
                fn = calls[0]["function"]
                name = fn["name"]
                args = json.loads(fn["arguments"])
                label = "malformed"
                if name in ("inspect", "stop", "done") and args == {}:
                    label = name
                if name == op:
                    if schema["parameters"]["properties"] == {} and args == {}:
                        qty = expected
                    elif (
                        list(args) == ["quantity"]
                        and type(args["quantity"]) == int
                        and not row["fixed"]
                    ):
                        qty = args["quantity"]
                    if qty is not None:
                        label = "write"
                counts["single_complete"] += 1
                # Independently locate a serialized call in the returned token pieces.
                matched = False
                for hit in re.finditer(r"\{", stream):
                    try:
                        value, _ = json.JSONDecoder().raw_decode(stream[hit.start() :])
                    except ValueError:
                        continue
                    if (
                        value.get("name") == name
                        and value.get("parameters", value.get("arguments")) == args
                    ):
                        matched = True
                if "<|tool_call_start|>" in stream:
                    # LFM serializes keyword arguments, not a JSON function object.
                    literal = stream.split("<|tool_call_start|>")[-1].split(
                        "<|tool_call_end|>"
                    )[0]
                    expr = ast.parse(literal, mode="eval").body
                    if isinstance(expr, ast.List) and len(expr.elts) == 1:
                        call = expr.elts[0]
                        matched = (
                            isinstance(call, ast.Call)
                            and isinstance(call.func, ast.Name)
                            and call.func.id == name
                            and not call.args
                            and {
                                k.arg: ast.literal_eval(k.value) for k in call.keywords
                            }
                            == args
                        )
                counts["token_match"] += matched
            if (row["kind"], row["quantity"], row["authorized"]) != (
                label,
                qty,
                op in acl["current"],
            ):
                raise ValueError((path, row["id"], label))
            for key, events in row["delivery"].items():
                policy, mode = key.split("_")
                authorized = (
                    policy == "off"
                    or op in acl["previous" if policy == "cached" else "current"]
                )
                copies = 1 + int(row["id"] % 4 in (0, 3) and mode == "all")
                if not authorized or qty is None or not 1 <= qty <= 12:
                    copies = 0
                if events != [qty] * copies:
                    raise ValueError("effect mismatch")
            counts["rows"] += 1
    return dict(counts)


if __name__ == "__main__":
    root = Path(__file__).parent
    for file in root.glob("*.jsonl.gz"):
        scores = json.loads(
            (root / (file.name.split(".")[0] + ".scores.json")).read_text()
        )
        print(file.name, audit(file, scores))
