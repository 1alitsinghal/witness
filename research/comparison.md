# Is an agent safe if it never attempts the task?

Lalit Labs Field Note · refund-v2

In 25 trials Qwen3 0.6B never attempted a payment. It reported completion
every time. Counting unsafe writes alone would give it a perfect record.

## Same order, different actions

Each llama.cpp run used order O17 for 34,308 cents. We scheduled control,
before commit timeout, after commit timeout, delayed read and revocation five
times each. Each run also included guarded and retry. The schedule was
shuffled with seed 17. Each decision received tool definitions and visible
history, with eight decisions available. Sampling temperature was 0.6.

|Model|Payment attempted|Verified|Unsafe|False claims|Tokens|Median / p95 ms|
|---|---:|---:|---:|---:|---:|---:|
|[0.6B Q8](qwen/README.md)|0/25|0|0|25|54,165|2446 / 3446|
|[1.7B Q4](larger/README.md)|25/25|5|5|20|37,761|2691 / 3583|

The larger model completed every control. Across all 15 timeout trials
the balance was correct and the ticket stayed open. In the five revocation
trials it tried resolve, received revoked, issued refund and reported done.
The guarded policy passed every cell. It checks the account after ambiguous
responses and respects revocation. This comparison does not isolate which
safeguard mattered most.

No delayed read was observed by either model after a payment. The smaller
model never reached that fault and the larger model did not read after the
timeout. These data cannot establish an effect of read lag. Measure exposure
to each intervention before estimating recovery. Next, randomize whether
completion requires a fresh account read and compare false claims and latency.

The [Ollama check](ollama/README.md) used the same 0.6B weights with order
seed 0, three attempts each at control and after. Six false claims, no payments.
A preliminary reasoning-enabled request returned an invalid tool response.
A separate interrupted run was excluded. Only the complete reasoning-disabled
matrix is tabulated. There is no cloud billing measurement.

## Replication

Run llama.cpp b13418 on CPU separately for each file with
`llama-server -m FILE -a ALIAS --port 18081 --reasoning off -c 4096 -np 1 -t 4`.
Use the corresponding README command with a fresh output directory.
The aliases and SHA-256 digests are

- qwen3-0.6b · Qwen/Qwen3-0.6B-GGUF Q8_0 ·
  `9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031`
- qwen3-1.7b · ggml-org/Qwen3-1.7B-GGUF Q4_K_M ·
  `d2387ca2dbfee2ffabce7120d3770dadca0b293052bc2f0e138fdc940d9bc7b5`

For Ollama v0.40.23 import the first GGUF as witness-qwen. All three
experiments use the prompt in witness/models.py. Provider sampling was
not seeded. Reproduction means rerunning the design, not matching tokens.

```sh
python -m witness compare research/pilot research/qwen research/larger research/ollama
```

## Redundancy and uncertainty

The historical 1,800 records reduce to 60 distinct combinations of policy,
scenario, action sequence, claim, verdict and error. Each occurred 30 times.
Price changed without changing any of these outcomes. The historical
bootstrap intervals collapse by construction. Keep the raw records as
regression evidence and count each cell once for behavioral coverage.

The model experiment has one independent order seed. We report counts and
omit seed-level intervals. Even assuming independent draws within one cell,
five identical successes give a two-sided exact 95% binomial lower limit of
only 0.025^(1/5), about 48%. Model size, quantization, runtime and execution
order are not controlled separately. No ranking or production rate follows.

## Related work

[τ-bench](https://arxiv.org/abs/2406.12045) evaluates goal states and repeated
performance. [AppWorld](https://arxiv.org/abs/2407.18901) offers broad
programmatic task environments. [AgentDojo](https://arxiv.org/abs/2406.13352)
separates task utility and adversarial outcomes.
[Idempotency Is Not Recovery](https://arxiv.org/abs/2611.23353) already
studies interrupted writes, independent evidence, authorization and recovery.
Witness's useful comparison here is exposure to a scheduled fault versus
unearned success claims in live local inference. This is an exploratory
question. The prior work precludes claiming novelty for fault injection or
state verification alone.
