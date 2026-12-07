# FedRAMP reuse records across five exports

Run 465 follows the [Run 464 cross-section](FEDRAMP_REUSE.md) across the
five daily exports from December 3 through 7, 2026. A frozen design and five
byte pins are in [the panel source directory](../empirical/fedramp_reuse_panel).
The source is the [official FedRAMP Marketplace export](https://github.com/FedRAMP/marketplace-fedramp-gov-data),
not agency authorization letters or live deployment records.

| Endpoint quantity | Dec 3 | Dec 7 |
| --- | ---: | ---: |
| Authorization-register UUIDs | 6,118 | 6,120 |
| Distinct active-and-reuse literal offering–agency pairs | 2,688 | 2,690 |
| Those pairs with any recorded expiration at or after their export clock | 826 | 821 |

Two UUIDs and two literal pairs appear on December 4; none disappear.
One new record has a blank expiration and the other adds a timestamp
witness. Among the 6,118 continuing UUIDs, none changes in the five
tracked fields (product, agency, active and reuse flags, stored expiration
string). Six continuing records cross from at-or-after to earlier solely
because the clock advances. That is also six distinct lost timestamp
witnesses in this window. Holding the December 3 rows fixed but applying
the December 7 clock takes 826 to 820 pairs. Updating to the December 7
rows at that same clock then adds one, giving 821. The four daily
(clock, registry) count contributions are (0,+1), (−2,0), (−3,0),
and (−1,0). One literal blank-agency pair remains in both endpoints.

**Why it matters for the model.** Common certification evidence and local
agency authorization are separate in the [FedRAMP agency guide](https://www.fedramp.gov/2026/agencies/use/).
This observed four-day contrast shows why a simulated local authorization
signal needs distinct record, clock, and usable-service states: a flat
or rising registry scope can coexist with a falling timestamp count.
The file does not reveal official operative expiration, continuing use,
review delay, renewal, adoption, finance, or governance behavior. Two
exports can conceal interim events; this short window is not a transition
rate for the society model. The registry residual is an explicitly ordered
arithmetic decomposition, not a causal effect. No simulator defaults or
regime comparisons change.

**Verification.** Python verifies unique UUIDs, exact pin bytes and zoned
clocks before reproducing all five comparisons. A separate SQLite
implementation uses integer microseconds and reconstructs state and pair
transitions. Lean 4 proves the conditional set-witness monotonicity and
signed accounting, not the empirical input or Python/SQL equivalence.

From the repository root, with the read-only pinned JSONs in `../source`:

```sh
python -m empirical.fedramp_reuse_panel.report --source ../source --output /tmp/reuse-panel.json
cmp /tmp/reuse-panel.json empirical/fedramp_reuse_panel/report.json
python empirical/fedramp_reuse_panel/independent.py --source ../source | diff -u empirical/fedramp_reuse_panel/INDEPENDENT.txt -
python -m unittest discover -s empirical/tests -p test_fedramp_reuse_panel.py -v
```
