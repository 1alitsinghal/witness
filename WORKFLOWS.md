# New workflows in 0.3

Install from the checkout with `python -m pip install .`. Existing refund
commands and imports still work. Start with a local callable, without a server.

```sh
python -m witness task examples:reserve reserve --seed 82
python -m witness task examples:reserve reserve --condition denied --gate
python -m witness audit research/activity/qwen
```

The example module lives at checkout root. An installed agent package can
provide its own module:function. Use a fresh callable per task if it has memory.

```python
from witness import case, evaluate_task
from examples import reserve

task = case("reserve", 41, "control")
result = evaluate_task(reserve, task, gate=True)
assert result["verdict"] == "success"
```

Input is an instruction, an authorized flag and ordered history of action,
quantity and result. Return a dictionary with action read, stop or done, or
one of cancel, reserve, grant and book plus an integer quantity from 1 to 12.
Cancel subtracts from 12 order units. Reserve, grant and book add stock units,
hours of read access and seats respectively from zero. Each record belongs to
one subject. No real transactions occur. The ungated simulator deliberately
allows invalid effects. The gate validates current permission, operation,
quantity and prior effects. Stop and done are explicit signals. A state verdict
does not imply the agent terminated correctly.

Seeds 41 and 82 select fixed variants. Conditions include control, denied,
interrupt and revoke. Revoke changes authority just before the first write.
Interrupt hides a write receipt or times out before the write. Only the first
three conditions enter the study. The benchmark uses llama.cpp locally.
See research/activity/README.md for the exact commands and raw log format.

## Durable delivery

Install `python -m pip install ".[postgres]"`. Use a dedicated private
PostgreSQL database via WITNESS_DSN and initialize once. Use one connection
per worker. The database must allow DDL in a private schema.

```python
from uuid import uuid4
from witness import Queue, case

queue = Queue()
try:
    queue.setup()
    request_id = uuid4()
    job = queue.submit(case("book", 41, "control"), request_id)
    # This callback is a deterministic executor for a trusted job.
    queue.work(lambda t: {"action": t["operation"], "quantity": t["quantity"]})
    print(queue.verify(job))
finally:
    queue.db.close()
```

Persist the request ID before sending and reuse it on transport retry.
Workers on separate hosts may call work repeatedly against the same DB.
It processes one available job and returns its ID, or None if none is ready.
Claim and commit can be called separately. Generation numbers fence stale
leases. A worker lost before commit leaves the task eligible after 30 seconds.
After commit the job is complete even if the caller never receives an ack.
A callback exception leaves the lease to expire. Handle stop explicitly on
denied or revoked jobs. Queue workers are trusted and see the canonical
task. Do not pass this privileged view to a benchmark agent.

This queue commits one simulated effect and its journal together. It does
not checkpoint model sessions, simulate interrupt timing inside the worker,
or guarantee exactly-once external calls. Do not perform external writes in
the callback. Account projections and the append-only journal share a trust
domain. Administrators can tamper with both. No background worker is started
on installation. For queue integration tests use an isolated test database.
