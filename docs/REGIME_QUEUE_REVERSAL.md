# Does a migration queue change who gets to exit?

The [request audit](REGIME_QUEUE_REQUEST_AUDIT.md) followed the order
that actually ran. It could not tell whether other applicants would
have crossed under another order. This paired synthetic check branches
at the opening of queue 3, in the same 48 worlds from the
[frozen single-queue forecast](REGIME_SINGLE_QUEUE_FORECAST.md).

The intervention reverses the full default rotated list of households
for that queue only. It does not change households, opening state, the
destination ordering or fallback within a household's applications, the
gate or fees. The same live gate logic runs in both copies, so earlier
commits can change later applicants' options. Only the original arm is
advanced beyond the queue for frozen baseline trace verification. The
alternate arm's later welfare, deaths and migrations are not outcomes.

The code checks the paired opening digest, exact reversal of the ordered
roster, no randomness consumed in either queue, live commit destinations
and migration cost balances. The baseline simulation, including its
post-queue trace and closing random state, matches a plain observer-free
run; the trace and opening cohort counts match the frozen forecast.
Only living founders who have never crossed at queue opening enter the
paired founder table. All-household commits and costs are tracked separately.

## Results

| Opening founder cohort | Both | Baseline only | Reversed only | Neither | Baseline → reversed |
|---|---:|---:|---:|---:|---:|
| All 530 exposures | 28 | 5 | 7 | 490 | 33 → 35 |
| Abundant | 15 | 1 | 4 | 248 | 16 → 19 |
| Constrained | 13 | 4 | 3 | 242 | 17 → 16 |
| Hereditary origin | 8 | 3 | 3 | 122 | 11 → 11 |
| Neomonarchy origin | 8 | 1 | 0 | 153 | 9 → 8 |
| Resident-vote origin | 12 | 1 | 4 | 215 | 13 → 16 |

None of the 28 eligible founder exposures crossing in both arms switched
destinations. The 12 changed crossing decisions occur in only four
worlds from two seeds, with nine concentrated in two worlds. The all-
household commit count is 99 in each arm, despite these identity
changes. In the hereditary-origin subset, equal founder counts still
hide six different paired crossing decisions.

`lean/QueuePairing.lean` proves the counting identity for matched binary
outcomes: baseline plus gains equals reversal plus losses. In particular,
equal aggregate crossing counts imply equal gains and losses, not that
everyone's status stays unchanged. Lean does not verify opening state
parity, prove the observed effect of order reversal, or model people.

These are dependent synthetic exposures and a single alternative
ordering, not randomized evidence about people or a regime comparison.
The same gate settings can select different people when earlier
applications change the live state. This does not isolate which gate is
causally responsible, generalize to all orderings, estimate moving
costs in real societies, or establish an effect on ruler incentives.
The default simulator order is unchanged. See the [live gate audit](REGIME_QUEUE_GATE_AUDIT.md) for the matched request receipts.

```sh
python -m validation.regime_queue_reversal.assay
python -m unittest discover -s tests -p 'test_regime_queue_reversal.py'
```
