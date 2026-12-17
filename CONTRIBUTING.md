# Contributing to Witness

Use Python 3.11+ in a virtual environment. From the checkout run

```sh
python -m pip install .
python -m unittest discover -s tests
python research/release/verify.py
python -m research.boundary.build
git diff --exit-code -- research/boundary
```

Use Python 3.12 for exact study reproduction. For the seven PostgreSQL
checks, install `.[postgres]` and set WITNESS_DSN for a disposable database
with schema creation privileges. Never use customer data or production roles.

Include the smallest failing synthetic trace, the rule being tested and the
before/after outcome. If a change alters a score, add a regression test,
version the new design and preserve earlier evidence. Keep raw responses
separate from derived reports. Describe exclusions and any AI assistance.

No external calls are required for the commands above. Do not commit API
keys, credentials, model weights, unreviewed logs or local environments.
See [security](SECURITY.md). Publication and contributions that require a
license grant must wait until terms are confirmed.
