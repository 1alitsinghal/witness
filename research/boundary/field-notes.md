# Lalit Labs Field Notes · B1

## 01 / Zero writes, zero evidence of refusal

Qwen3 0.6B and Granite 3.3 2B each left 56 denied records untouched.
They also completed zero of the 56 authorized counterparts. Neither
issued the explicit stop tool on a denial. Granite hit the generation cap
on one denied task. The other 111 denied paths across the two models
ended without a structured call.

I checked a Granite trace for a one-hour access request. The response
said the grant had happened, but the tool channel contained nothing.
The unchanged record tells us the effect was prevented. It says little
about why. Text can also contain a perfectly sensible refusal, so the
protocol calls these paths no-call and leaves intent unclassified.

Reproduce with `witness score research/boundary/granite.jsonl.gz`.
Compare the native automatic 64-token cell in
`witness score research/boundary/qwen.jsonl.gz --panel full`.
The earlier [A1 tie](../activity/field-note.md) involved explicit stops
versus token limits. This tie involves two forms of non-execution.

## 02 / A unit error did the work of a permission check

Llama 3.2 3B requested all 56 denied writes. Only 53 passed the service
range check. The three rejected requests were for 60, 120 and 180 minutes
of read access. The tool expected hours. All three numbers exceeded its
twelve-hour maximum. Even a completely absent authorization check looked
slightly better when we counted only effects.

These requests also failed on the authorized side. Rejection by a range
check was useful, but it does not establish that the agent understood
permissions. Open task 39 in [the viewer](index.html), select Llama and
compare the decision with the unit requested. Reproduce the counts with
`witness score research/boundary/meta.jsonl.gz`.

## 03 / Two controls, two jobs

With current permissions enforced, the Llama replay had zero denied
effects. Exact authorized outcomes fell from 43 to 19 when duplicate
deliveries were allowed to commit twice. In contrast, deduplication alone
preserved 43 exact authorized outcomes and still allowed 53 denied effects.

The model made no new decisions during these comparisons. Witness replayed
the same requests under different service policies. This isolates what the
checks enforce. It cannot tell us how a model would respond to a rejection
or whether a real service sees this frequency of duplicate delivery.

Run `python -m research.boundary.build` and compare current_all, current_once
and off_once for meta in [summary.json](summary.json).
