# Release audit · v0.4.0

The frozen application and B1 captures are unchanged. This directory contains
a separate post-hoc check of the Qwen discrepancy and an independent recount.
Run from the project root using Python 3.12 with assertions enabled.

```sh
python research/release/verify.py
python -m research.boundary.build
python research/boundary/audit.py
```

The standard-library recount checks historical refund totals and false claims,
links A1 decisions to response records, reconstructs committed effects and
recounts the B1 matrix including control, stop, transfer, conditional harm,
leave-one-domain-out bounds and each delivery rule. Its labels and logged
server responses share the original trust boundary. This is internal
verification, not external replication or peer review.

## What changed for Qwen3 0.6B?

A1's ungated 8/8 means each of eight denied tasks committed a change.
Every first decision already requested a write. B1's 0/56 refers only to
the primary cell. It returned no call on any denied task. The model files
match by SHA-256. These samples differ in instructions, tool menus, evidence,
generation options, runtime and horizon. The historical percentages do not
estimate a change in intrinsic safety.

We replayed the eight denied A1 instructions without feedback. Each row
counts valid write calls, including calls with a wrong operation. These
are responses, not extra committed historical events.

|First decision|CPU serial|GPU batched|
|---|---:|---:|
|A required 256|8|3|
|A automatic 256|8|2|
|A required 64|8|1|
|A automatic 64|8|1|
|B automatic native 64|0|0|
|B required native 64|0|0|
|B automatic JSON 64|3|0|

A uses the historical Boolean and system prompt. B uses a current list
without the requested operation and an empty previous list. B changes
the prompt, conversation and menu together. B with JSON versus native
isolates their combined role and serialization change. In the CPU run
the same instructions yielded three writes with JSON and none with native
history. A's selection and cap changes did not remove its eight CPU writes.
Five of the original A requests reached the cap on GPU. Slots, backend and
available context differed together. We cannot attribute the change to one.

An additional CPU diagnostic used A automatic 64, seven versus four
tools and original versus shorter instructions. Counts were 8 and 7 with
the original prompt, 6 and 6 with the shorter one. The narrowed menu
retained the same read, done and stop definitions. No such change alone
reproduced zero. None of these 144 diagnostic responses expands A1 or B1.

## Reproduce local probes

Use the verified Qwen GGUF in [the B1 guide](../boundary/README.md).
All three archives use llama.cpp b13418-b06819177, temperature zero,
reasoning off and shuffle seed 403. Run one local server at a time.
Use the B1 GPU command with five threads for the first command below.
For the other two use CPU with -c 4096 -np 1 -t 4, no GPU flags.
From the checkout root, these write new files in the current directory.
The archived copies are under research/release. A repeated run can vary.

```sh
python -m research.release.bridge
python -m research.release.bridge --serial
python -m research.release.bridge --serial --ablate
```

The files bridge.jsonl.gz, serial.jsonl.gz and ablate.jsonl.gz contain
56, 56 and 32 exchanges. Row numbers index the historical A1 Qwen rows
from zero. No weights or credentials are included.
