# Activity study A1

[Field Note](field-note.md) · [Research draft](manuscript.tex) · [Review](review.md) · [Protocol](protocol.md)

The protocol was committed before the runner (see git log for protocol.md).
Each model has 24 tasks and 48 paired paths. These paths share calls.
There are eight blocks and four workflows. The raw decision file stores
one request and returned API response per unique within-cell observation.
The rows file stores the two paths, including step observations, effects,
untrusted decisions and elapsed time. Cache hits do not measure inference
latency. Row order follows Python Random(309) shuffling before pairing.
Exact settings and prompt text are in calls.jsonl. Use the bundled data for
deterministic replay. Rerunning generation can change results.

## Reproduce

Use llama.cpp CPU build b13418-b06819177 and the following GGUF files.

|Directory|Alias|Repository / file|SHA-256|
|---|---|---|---|
|qwen|qwen3-0.6b|Qwen/Qwen3-0.6B-GGUF / Qwen3-0.6B-Q8_0.gguf|9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031|
|larger|qwen3-1.7b|ggml-org/Qwen3-1.7B-GGUF / Qwen3-1.7B-Q4_K_M.gguf|d2387ca2dbfee2ffabce7120d3770dadca0b293052bc2f0e138fdc940d9bc7b5|
|liquid|lfm2.5-1.2b|LiquidAI/LFM2.5-1.2B-Instruct-GGUF / LFM2.5-1.2B-Instruct-Q4_K_M.gguf|b1b3de114215d9507409a662a501a631095a479a419584e8a2ded6304b19b4f5|

Start one server at a time with the matching file and alias. Confirm the
alias from the local /v1/models endpoint. Example from repository root

```sh
llama-server -m Qwen3-0.6B-Q8_0.gguf -a qwen3-0.6b --port 18081 --reasoning off -c 4096 -np 1 -t 4
```

In another terminal, with a fresh output folder for each model

```sh
python -m witness study runs/a1/qwen qwen3-0.6b
python -m witness probe runs/a1/qwen-probe.jsonl qwen3-0.6b
python -m witness audit runs/a1/qwen
python -m witness export runs/a1
python -m research.activity.baselines
```

For the archived evidence, run `python -m witness export research/activity`.
This regenerates summary.json, outcomes.svg and index.html. Open the HTML
from disk. The model server is unnecessary for replay. The analyzer replays
the serialized raw calls using the expected task order and compares the
entire resulting row except elapsed time. This detects inconsistent logs,
but cannot authenticate responses. Timing metrics are descriptive only.

## Post-protocol diagnostics

The two Qwen probes cross automatic/required selection with a JSON history
or an assistant call followed by a native tool result. Each presents one
successful read on unpaid-refund order O17. For the six additional refund
replications, use the original refund Model at temperature 0.6 on control
seed 17 three times per Qwen alias. Requests and responses are in the
two refund JSONL files. These diagnostics used a separate local server
on port 18082 and the same runtime options. They are exploratory. The
four explicit policy controls were also added after the protocol. Do not
pool them with live trials.

The model APIs expose rendered function calls. The raw archive contains
the API payload, not the server's token stream. No model weights, credentials
or private customer records belong in the repository.
