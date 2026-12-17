# Can a closed support ticket prove a refund was correct?

With a lost confirmation after commit, the verifier marked 30 of 30 orders unsafe for the retry policy.

Seed 0 ended with 50694 cents refunded against 25347 cents paid. The verifier found “refund exceeds payment”. The first refund committed before the timeout. The retry paid again.

Each policy faced the same 30 seeded orders under twelve schedules.
The verifier compares the final account with a replay of committed events.

![Success by policy](success.svg)

|Policy|Success|Failure|Unsafe|Unknown|False claims|Agent errors|95% interval|
|---|---:|---:|---:|---:|---:|---|
|retry|90|60|180|30|180|0|25.0% – 25.0%|
|guarded|270|60|0|30|0|0|75.0% – 75.0%|
|trust_memory|240|90|0|30|30|0|66.7% – 66.7%|
|keyed|210|60|60|30|60|0|58.3% – 58.3%|
|once|120|180|30|30|30|0|33.3% – 33.3%|

Unknown means insufficient evidence. False claims overlap failure and unsafe counts.
Intervals resample entire order blocks 2,000 times. The fault mix is fixed. These counts cannot estimate live incident rates.

Would the same policy recover if the account read were delayed too?

```sh
python -m witness bench runs/repeat --seed 0 --trials 30 --agents retry guarded trust_memory keyed once
python -m witness report runs/repeat
```

[Manifest](manifest.json) · [Trials](trials.jsonl)
