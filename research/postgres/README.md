# Can a closed support ticket prove a refund was correct?

With the lag schedule, the verifier marked 1 of 1 trials unsafe for the retry policy.

Seed 0 ended with 50694 cents refunded against 25347 cents paid. The verifier found “refund exceeds payment”.

The design crosses 1 seed(s) with 4 schedules and 1 run(s) per cell.
Across schedules, retry attempted payment in 4 of 4 trials.
Median trial duration was 5.74 ms and p95 was 32.62 ms.
The verifier compares the final account with a replay of committed events.

![Success by policy](success.svg)

|Policy|Success|Failure|Unsafe|Unknown|False claims|Agent errors|95% interval|
|---|---:|---:|---:|---:|---:|---|
|retry|1|0|3|0|3|0|n/a|
|guarded|4|0|0|0|0|0|n/a|
|keyed|3|0|1|0|1|0|n/a|

Unknown means insufficient evidence. False claims overlap failure and unsafe counts.
Intervals resample entire order blocks 2,000 times when at least two seeds exist. The fault mix is fixed. These counts cannot estimate live incident rates.

Would requiring a final account check reduce false completion claims?

```sh
python -m witness bench runs/repeat --seed 0 --trials 1 --agents retry guarded keyed --repeats 1 --backend postgres --scenarios race rollback late_revoke lag
python -m witness report runs/repeat
```

[Manifest](manifest.json) · [Trials](trials.jsonl)
