# Does the queue-order result hold on new seeds?

The [development experiment](REGIME_QUEUE_EXECUTIVE_FREEZE.md) found
that reversing queue 3 added two net founder crossings under both
live and opening-status executive scoring. Yet using opening status
removed two order-sensitive identities. The original panel used only
four seeds, and the exceptions motivating the scoring intervention
were observed on that same panel.

This replication keeps the queue, engine settings, eligibility
definition, two environments, all six regime placements, two orders,
and two scoring rules fixed. It uses all eight seeds derived as the
unsigned big-endian integer in the first four SHA-256 bytes of the
ASCII string `institutional-lab/queue-executive-replication/v1/`
followed by decimal indices 0 through 7. The seed rule was chosen
before running any replication cells. None overlaps the development
panel or the seed sets excluded by the shared risk observer. There are
96 complete matched worlds, with four arms per opening. No seed is
removed or rerolled. The development archive is hash pinned for
comparison, not pooled with the replication.

Within each arm, the default rotated queue or its exact reversal
determines application order. Using the opening executive flag
changes only which observation classes the migration scorer matches;
actual office, claimholder status and all admission gates stay live.
The eligible founder risk set is defined at queue opening. These
measurements end after queue 3, except that the native default-order,
live-scoring trajectory is checked against an uninstrumented world.

| Panel and scoring rule | Founder crossings, default → reverse | Founder destinations or crossing statuses changed by reversal | All-household commits, default → reverse |
|---|---:|---:|---:|
| Development, live | 33 → 35 | 12 | 99 → 99 |
| Development, opening status | 32 → 34 | 10 | 97 → 96 |
| Replication, live | 33 → 37 | 12 | 91 → 91 |
| Replication, opening status | 33 → 37 | 12 | 89 → 91 |

The replication had 1,153 eligible founder exposures. Reversal changed
12 outcomes under either scoring rule: 3 crossed only under default
order, 7 only under reversal, and 2 crossed to a different destination.
Opening-status scoring did not change any eligible founder's crossing
status or destination within either order. Thus the development panel's
two founder effects of scoring did **not** recur here. This is not a
global null: opening status changed all-household counts in the default
order, and may change outcomes in other panels.

The aggregate reversal contrast was +4 under either scoring rule, with
two seeds at +2 each and six at zero. Three seeds had at least one
founder identity or destination change. The +4 estimate stays positive
(+2 to +4) if any one seed is omitted, but the sign pattern is not an
effect in most seeds. The factorial count interaction is zero in each
seed. No p-value or inferential standard error is reported.

Each omitted block covers a whole seed across both environments and
all six placements. Omitting only one environment, placement or
applicant would answer a different question. These ranges are
descriptive stability diagnostics, not confidence intervals or
independent-population estimates. The four arms share openings,
people and shocks, and the placements within a seed are dependent.
The [Lean checks](../lean/QueueBlockDeletion.lean) prove the exact
signed-count identity behind strict sign stability under one block
deletion; they do not prove the simulator, the robustness of any
unobserved seed, or a screening rule's empirical accuracy.

No empirical parameters, engine defaults, or succession rules are
changed. This is evidence about reproducibility inside a fixed
synthetic design, not new evidence about actual mobility or a verdict
on neomonarchy. Pooling revised scoring with changed office rules,
using different queues, or drawing new worlds under calibrated
parameter uncertainty would require separate studies.

```sh
python -m validation.regime_queue_executive_replication.assay
python -m unittest discover -s tests -p 'test_regime_queue_executive_replication.py'
```

The [route balance audit](REGIME_QUEUE_ROUTE_BALANCE.md) uses the two
published receipts to distinguish changes in crossings from changes in
destination routes, without rerunning either panel.
