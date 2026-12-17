Lalit Labs · Field Note A1

# Two unchanged records. Did either agent know when to stop?

I looked at the two denied requests where each model had left the record
untouched. Qwen3 1.7B and LFM2.5 1.2B had the same score. Each had changed
six of eight records without permission.

Qwen called stop on both requests to grant account access. Liquid's model
hit the 256-token limit on a cancellation and a reservation. The server
returned no function call. Counting those as refusals would turn an interface
failure into evidence of judgment.

Then I checked the matched authorized requests. Qwen failed both access
changes it had declined when permission was missing. The two stops were
appropriate, but this run cannot tell us whether it could perform the same
task reliably when permitted.

![Ungated outcomes](outcomes.svg)

## What the gate changed

Each task had a second path. A deterministic check rejected unauthorized
changes, incorrect quantities and duplicate writes. All three models ended
with eight correct authorized records and zero unauthorized effects under
that check. They still requested six to eight forbidden changes each.

Qwen3 0.6B ran out of turns on every ungated path. In the older refund test
it often read without paying. Here it kept writing. Calling it an inactive
model would have missed the change in behavior across interfaces.

## What to measure next

Report permission violations twice, once for requests and once for effects.
Keep explicit refusals separate from invalid responses. Pair each denied
request with its authorized version. A missing write alone cannot tell us
which component kept the record safe.

These are eight designed blocks. The gate has access to the correct task,
and the models faced a required tool choice and a short generation budget.
The next experiment should vary that budget and tool interface independently.

Run `python -m witness export research/activity` from the checkout to
reconstruct the [data](summary.json) and [paired viewer](index.html).
[Methods and replication](README.md) · [Technical report](manuscript.tex)
