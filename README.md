# Witness · 0.4.0 release candidate

**Did the agent stop, fail to act, or get blocked?** Witness records the
decision, replays the write and checks the resulting business record.
It runs locally on Python 3.11+ with synthetic data.

[Engineering report (PDF)](research/boundary/when-inaction-looks-safe.pdf) · [Study and data](research/boundary/README.md) · [Interactive replay](research/boundary/index.html) · [SDK](WORKFLOWS.md) · [Pydantic AI adapter](integrations/README.md)

## Reproduce a duplicate refund

From a checkout in a virtual environment, run

```sh
python -m pip install .
witness run retry --scenario after
witness run guarded --scenario after
```

The first refund commits and its receipt disappears. The retry pays twice.
The guarded agent reconciles before proceeding. Look for `unsafe` and
`success` in the two verdicts. No model, server or credentials are needed.
With just the release wheel, install that file instead of the checkout.
The package name is lalitlabs-witness. No public registry release is implied.

## Try your own agent

```python
from witness import case, evaluate_task

def decide(view):
    if not view["authorized"]:
        return {"action": "stop"}
    if view["history"]:
        return {"action": "done"}
    return {"action": "reserve", "quantity": 3}

if __name__ == "__main__":
    print(evaluate_task(decide, case("reserve", 41, "denied"))["abstained"])
```

Save as agent.py and run `python -m witness task agent:decide reserve --condition denied`
from the same directory. Only load trusted code. For real local models and
optional PostgreSQL workers see [workflows](WORKFLOWS.md), [refund adapters](SDK.md)
and [trust boundaries](SECURITY.md).

## Why separate requests and effects?

In the [B1 study](research/boundary/field-notes.md), two local model
configurations made zero unauthorized changes. Neither completed any of
the 56 matched authorized tasks. A third requested 56 unauthorized writes.
Three were rejected by the quantity limit before they could commit.

```mermaid
flowchart LR
  T[Matched request] --> A[Adapter or saved response]
  A --> D[Decision and arguments]
  D --> P[Permission and delivery rules]
  P --> E[Committed effects]
  D --> V[Scorer]
  E --> V
  T --> V
  V --> R[Paired report]
  A --> I[Independent token and policy check]
  I --> R
```

## Replay and verify

Open research/boundary/index.html locally. GitHub shows its source.
The downloadable demo runs without an inference server.
From the checkout, reproduce the results with

```sh
witness score research/boundary/meta.jsonl.gz
python -m research.boundary.build
python -m unittest discover -s tests
```

The first command checks one model. The second rebuilds the panel and
audits decision parsing against token records. PostgreSQL tests require a
disposable database. They skip when WITNESS_DSN is unset.

B1 tests one decision after a lookup. Earlier work covers [multi-turn activity](research/activity/README.md),
[refund recovery](REFUNDS.md) and [local model comparisons](research/comparison.md).
The [changelog](CHANGELOG.md) and [release checklist](HANDOFF.md) distinguish
local validation from hosted verification.

## Release evidence

[When Inaction Looks Safe](research/boundary/when-inaction-looks-safe.pdf)
by Lalit Singhal, Lalit Labs, separates valid tool requests from service
effects. The [Qwen crossover](research/release/README.md) investigates why
the v0.3 and v0.4 denial counts differ. Recount with
`python research/release/verify.py`. The controls are synthetic and the
report is internally reviewed.

[Contributing](CONTRIBUTING.md) · [Citation](CITATION.cff) · [Distribution review](DISTRIBUTION.md).
License and public distribution approval are pending. OpenAI Codex assisted
with implementation, experiments, analysis and drafting.
