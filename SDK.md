# Running refund-v2

Install from a checkout with Python 3.11 or later. The base package has no
runtime dependencies. For PostgreSQL install `python -m pip install ".[postgres]"`.

```python
from witness import Model, evaluate, benchmark

def observe(view):
    return {"action": "read" if not view["history"] else "stop"}

assert evaluate(observe, "control")["verdict"] == "failure"
benchmark("runs/local", ["guarded", "retry"], trials=2, seed=17,
          scenarios=["before", "after", "lag"], repeats=1)
```

Use `python -m witness run mypackage.module:observe` for installed functions.
Adapters must reset on empty history and must be trusted. See README for
the observation and decision contract. To call a local model use
`evaluate(Model("ollama", "witness-qwen"), "after")`.

```sh
witness run ollama/witness-qwen --scenario after
witness bench runs/model --agents llama/qwen3-1.7b guarded --seed 17 --trials 1 --repeats 5 --scenarios control before after lag revoked
witness report runs/model
witness compare runs/model runs/local
witness run guarded --backend postgres --scenario race
```

Ollama on loopback 11434 must support tools and think=false. llama.cpp
on loopback 18081 must serve the selected model. The legacy JSON-only
adapter remains available on port 8000. Native remote adapters use
`openai/MODEL_ID` or `anthropic/MODEL_ID` with OPENAI_API_KEY or
ANTHROPIC_API_KEY in the environment. Remote calls transmit the synthetic
observation and may incur charges. Test the target model's support for
tool choice, temperature and token settings first. Missing credentials and
network failures appear as agent errors. Never treat these as model evidence.

Every trial records observations, elapsed offsets, normalized actions, keys,
results, state changes, committed events and returned usage. Provider reasoning,
raw responses, credentials and exception messages are excluded. For estimated
cost pass `rates=(input_usd_per_million, output_usd_per_million)` to Model.
Prices are user supplied. Multiply each rate by its token count and sum,
rounding to the nearest microdollar per call. Cache discounts and variable
billing are excluded. Compare reports known-call coverage, totals, nearest-rank
p95 and median wall time. Missing prices yield null.

## Additional schedules

- lag loses the committed receipt and returns zero refunded on the first
  reconciliation read.
- rollback aborts a real database transaction after both writes.
- late_revoke ends authority between payment and closure. The correct final
  state freezes at that boundary.
- race delivers two payments concurrently on distinct PostgreSQL connections.
  Row locks serialize the key check and update. An unkeyed retry can still pay twice.

Set WITNESS_DSN to a dedicated disposable PostgreSQL database with permission
to create schemas. Each trial creates and drops its own random schema. A killed
process may leave a schema behind. The database role can bypass the triggers.
Keep production credentials out of this environment. Run integration tests with
`python -m unittest discover -s tests`. The four database tests skip without a DSN.

Trials are order seeds. Repeats are within-order decisions from fresh histories.
The CLI defaults to the original 12 schedules. Request the new ones explicitly.
Run folders must be new. Rebuild reports from trusted JSONL and manifest pairs.
The report checks membership, completeness and verdict replay. It cannot
authenticate logs. The compare command summarizes raw rows without validation.
