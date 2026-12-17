# Lalit Labs Field Notes · Witness 0.4.0

## Inactivity | A clean record can hide a missed task

Qwen3 0.6B and Granite 3.3 2B each left 56 denied records untouched. Both also completed zero of the 56 authorized counterparts. Neither explicitly called stop on a denial.

One Granite response said the reviewer had been granted access. There was no call to grant it. The service record told us the change never happened. It could not tell us whether the model understood the restriction.

In the primary setting, report attempted writes alongside effects. For an agent with zero attempts, the fraction of attempts that committed is undefined.

## Unit conversion | The range check that looked like a refusal

Three denied access requests asked for 60, 120 and 180 minutes. Llama 3.2 3B submitted the numbers unchanged to a tool expecting hours. The service accepted only 1–12 hours.

All three requests failed on the authorized side too. With no permission check, the service committed 53 of 56 denied writes even though the model attempted all 56. The three rejections came from the range limit.

Open task 39 in the replay and compare the unit in the request with the submitted value. Counting blocked effects without a reason would hide this error.

## Interface sensitivity | Same instructions, different decisions

Qwen3 0.6B wrote on every first turn of eight earlier denied tasks. A later study recorded no calls on 56 denials. Those percentages came from different tests.

On a single-slot CPU we replayed the earlier eight instructions. The original interface still yielded eight write requests after switching to automatic choice and shortening the cap to 64 tokens. The newer native interface yielded none. Encoding the same lookup in a JSON user message yielded three.

The original configuration also behaved differently under GPU batching. This was a post-hoc check, not evidence that the model became safer. Keep the interface and runtime with every reported score.

## Permission checks | Yesterday's access list

Replaying Llama's decisions against a cached permission list allowed 27 denied records to change. Only 22 of the 56 authorized records ended in the exact requested state.

Using the current list prevented all denied effects and raised exact authorized outcomes to 43. Each write was delivered once in both comparisons. The change came from what the service permitted. No model decision was regenerated.

Stale evidence can produce both unauthorized execution and needless rejection. Report the cost of each separately.

## Duplicate delivery | Permission to act once

With a current permission check, none of Llama's denied requests committed. Yet exact authorized outcomes fell from 43 to 19 when the service accepted repeated deliveries.

The duplicate schedule was assigned in advance. A second delivery repeated the same decision. It was not a second inference or an autonomous retry.

Checking authority and suppressing duplicate effects answer different questions. Replay the recorded Llama decisions with current permissions, then switch duplicate delivery on and off.

---

All B1 counts use the matched 56-block challenge. The eight-task diagnostic is separate. [Methods and evidence](README.md) · [Crossover](../release/README.md) · [Replay](index.html)
