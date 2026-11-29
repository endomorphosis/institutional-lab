# What if the migration score used executive status at queue opening?

The [live gate audit](REGIME_QUEUE_GATE_AUDIT.md) found ten capacity
rejections and two score rejections at the winning destination among
the 12 founders whose queue-3 outcomes changed under reversal. In
both score cases the executive flag changed during the queue. The log
alone did not establish whether those outcomes would differ if the
score used opening rather than current status.

This follow-up crosses two queue orders (default rotation and its
reverse) with two scoring rules (current executive flag and the flag
at queue opening). All four arms start from each of the same 48
synthetic worlds. Only the executive bit used to choose matched
observations during migration ranking and request evaluation is
held fixed in the opening-status arms. Claimholder status, office
appointments, admission, treasury, capacity, fees and fallback still
use the engine's live logic. The scoring observations already stay
frozen in all four arms. Executives can still change after moves.
Only the default-order, live-scoring arm runs beyond queue 3, to
check the full frozen baseline trace.

| Scoring rule | Founder crossings, default → reverse | Founder identities changed by reversal | All households crossing, default → reverse |
|---|---:|---:|---:|
| Live executive flag | 33 → 35 | 12 | 99 → 99 |
| Opening executive flag | 32 → 34 | 10 | 97 → 96 |

The cohort has 530 eligible founder exposures. With opening-status
scoring, ten existing order-sensitive identities persist, two
disappear, and none emerge. Founders 8 and 21 in the constrained
seed-910 hereditary / neomonarchy / resident-vote placement no
longer cross in either order. No other eligible founder changes
destination or crossing status under the scoring rule within an
order. This result does not equate to a change in the admission
rule: different scores can change which destinations are requested
and who arrives before other households. The ten remaining flips are
the same identities that showed capacity rejections in the earlier
live-arm audit; this does not classify individual rejections afresh
in the opening-status arms.

For founders, the reversal's **net** effect stays +2 crossings, so the
pooled count interaction is zero despite a change in beneficiaries.
For all households the reversal's count contrast changes from 0 to
−1. The two denominators answer different questions. The
[Lean proof](../lean/QueueFactorial.lean) verifies that the count
interaction can be computed either from order contrasts or from
scoring-rule contrasts, and that common crossers cancel within each
paired count. It does not establish that the simulated interaction
must be zero or verify the engine.

This is a queue-local model intervention in one fixed synthetic
panel. It does not keep all other downstream states equal after
applications start, identify the first triggering move, remove
capacity limits, change succession rules, or validate migration
data. It is not an empirical regime effect or a result about the
long-term incentives of sovereign owners. Default code and empirical
calibration inputs are unchanged. A [new-seed replication](REGIME_QUEUE_EXECUTIVE_REPLICATION.md) checks whether the two founder scoring effects recur.

```sh
python -m validation.regime_queue_executive_freeze.assay
python -m unittest discover -s tests -p 'test_regime_queue_executive_freeze.py'
```
