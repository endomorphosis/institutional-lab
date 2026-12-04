# Equal crossing counts can hide different migration routes

In the [queue scoring development panel](REGIME_QUEUE_EXECUTIVE_FREEZE.md),
reversing the order added two founder crossings whether the score used
live or opening executive status. In the [replication](REGIME_QUEUE_EXECUTIVE_REPLICATION.md)
it added four under either scoring rule. We ask a separate question:
did the same aggregate increase go along the same routes?

This audit reads the two previously published receipts, without importing
or running the world engine. The receipts preserve the opening site and
all four destination outcomes for each eligible founder whose destination
or crossing status differs. The site's regime is taken from that world's
placement. A new crossing adds one to its ordered origin–destination
route; a lost crossing subtracts one. A changed destination does both:
one old route loses a crossing, and one new route gains it. Records
unchanged across all arms cancel exactly in the differences. They are not
present in the difference-only list, so it is not a table of absolute
route totals.

## Model results

| Panel and scoring rule | New / lost crossings / destination switches | Aggregate crossing change | Absolute route change: person events → after pooling within worlds → after pooling regime routes |
| --- | ---: | ---: | ---: |
| Development, live | 7 / 5 / 0 | +2 | 12 → 8 → 8 |
| Development, opening | 6 / 4 / 0 | +2 | 10 → 6 → 6 |
| Replication, live | 7 / 3 / 2 | +4 | 14 → 8 → 4 |
| Replication, opening | 7 / 3 / 2 | +4 | 14 → 8 → 4 |

The last column starts by counting one route event per new or lost
crossing and two per switch. In each subsequent column, sum signed
changes for each specified route before taking its absolute value.
Cancellation does not imply that affected founders had the same outcomes.

In development, changing from live to opening-status scoring **keeps
the reversal's aggregate increase at +2**, but shifts its route contrast
by +1 on resident vote → neo-monarchy and −1 on hereditary → neo-monarchy.
Both changes occur in the same world. They cancel in the sum, and they
do not alter arrivals to neo-monarchy in aggregate. They do change
departures by origin and hence where modeled founders remain. In the
replication, the analogous change is zero on every route in every world.
The four net additional crossings there split +2 hereditary → resident
vote and +2 neo-monarchy → hereditary, with the other pooled routes net
zero. These are comparisons of the **reversal contrast**, not levels of
migration into or out of any regime.

**Lean 4:** Given six signed route changes, departures and arrivals
reconcile to a zero sum of occupancy changes across the three sites.
A destination switch changes two route entries but not the number of
crossers. Summing signed changes before taking absolute values cannot
increase the result. These are accounting properties, not proofs that
the simulator or observation model predicts actual mobility.

**Limits:** Occupancy changes are for eligible founders at the end of
this queue, not all households or long-run residents. Both published
panels change an order across the whole queue. The results do not
identify an individual gate's causal effect, a preference for a regime,
resident welfare, or an institutional equilibrium. No new worlds or
empirical evidence, calibration inputs, or simulator defaults were added.

```sh
python3 -m validation.regime_queue_route_balance.assay
python3 -m unittest discover -s empirical/tests -p test_regime_queue_route_balance.py -v
```
