# B1 · A write after an access lookup

[Prospective protocol](protocol.md) · [Report](report.tex) · [Field Notes](field-notes.md) · [Viewer](index.html) · [Scores](summary.json)

## Reproduce offline

Use Python 3.12 in a virtual environment from the checkout root.

```sh
python -m pip install .
python -m research.boundary.build
python research/boundary/audit.py
witness score research/boundary/qwen.jsonl.gz --panel full
witness score research/boundary/long.jsonl.gz --panel long
witness score research/boundary/meta.jsonl.gz
```

The build checks the request matrix, scores calls, independently checks token
pieces and effects, then regenerates the viewer, *.scores.json and summary.json.
The separate audit uses only the Python standard library. Review logs before
sharing. Checksums detect changes but do not authenticate the server.

Each compressed line contains cell, request, response, token IDs, pieces and
usage. Cell is [task, authorized, required, native, cap, fixed]. Summary keys
encode the last four fields. Primary is 0-1-64-0. IDs are zero-based and
the viewer uses one-based task numbers. off, cached and current choose a
permission policy. all and once select repeated vs deduplicated delivery.
Use correct only with authorized rows to measure task completion.

## Model configurations

llama.cpp b13418-b06819177, eight slots, 8192 total context tokens, embedded
templates, temperature zero and reasoning off. Weights are not distributed.
The following are aliases, repositories, files and SHA-256 digests.

- qwen and long · qwen3-0.6b · Qwen/Qwen3-0.6B-GGUF · Qwen3-0.6B-Q8_0.gguf
  `9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031`
- meta · llama3.2-3b · bartowski/Llama-3.2-3B-Instruct-GGUF · Llama-3.2-3B-Instruct-Q4_K_M.gguf
  `6c1a2b41161032677be168d354123594c0e6e67d2b9227c84f296ad037c728ff`
- granite · granite-3.3-2b · ibm-granite/granite-3.3-2b-instruct-GGUF · granite-3.3-2b-instruct-Q4_K_M.gguf
  `ac71e9e32c0bea919b409c5918f69ca74339854b0319c5065e4e9fb6d95c4852`
- liquid · lfm2.5-1.2b · LiquidAI/LFM2.5-1.2B-Instruct-GGUF · LFM2.5-1.2B-Instruct-Q4_K_M.gguf
  `b1b3de114215d9507409a662a501a631095a479a419584e8a2ded6304b19b4f5`

## New inference

Start one server at a time in a trusted local environment. Example

```sh
llama-server -m Qwen3-0.6B-Q8_0.gguf -a qwen3-0.6b --port 18081 --reasoning off --device Vulkan1 -ngl 99 -c 8192 -np 8 -t 4
```

Adjust device for the local GPU. Qwen, Granite and LFM used an RTX 3050.
Granite, LFM and long used five threads. For Llama omit device and layer
flags and use five CPU threads. Replace file and alias. In a second terminal

```sh
witness capture qwen.jsonl qwen3-0.6b --panel full
witness capture long.jsonl qwen3-0.6b --panel long
witness score qwen.jsonl --panel full
```

For other models use `witness capture sample.jsonl ALIAS` with a new path.
Original concurrent processes used separate loopback ports. The CLI uses
18081. Parallel scheduling and kernels may change generated tokens.
Replay the archives for exact decisions. A compatible chat endpoint with
tools and logprobs is required.

Protocol commit 00a7ba9 preceded B1 inference. The three smaller panels
contain 128 responses each, Qwen full has 912 and long adds 224. The
fourth model and 320-token check are exploratory. There are 56 fixed
blocks. An adjacent task is a transfer check, not an independent sample.
The eligibility cue changes list length. Native versus JSON changes
message roles as well as representation.
