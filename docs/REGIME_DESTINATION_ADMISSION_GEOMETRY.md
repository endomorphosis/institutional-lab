# Where the fixed-total exit contrast comes from

**Post-hoc accounting of a simulation, not a new experiment.** In the
[384-world receiving-site panel](REGIME_DESTINATION_ADMISSION_RESULTS.md),
the three concentrated layouts averaged a smaller neo-relative alive-away
exit response than uniform. This replay separates routes by where the
roomier site sits. Endpoints at the roomier site increased for **all three**
origin regimes. The pooled relative contraction came mostly from the other
two classes of endpoint, not from fewer arrivals at the roomier site.

## Pair the geometry, not just the capacity total

At tick eight, classify each *living founder at a different physical site*
exactly once:

- **Roomier origin:** started at the site assigned 36 and ended at either other site.
- **Roomier destination:** started elsewhere and ended at the site assigned 36.
- **Neither:** started and ended at two distinct sites assigned 30.

These are endpoints, not direct paths: someone could have crossed twice
without the intermediate site being represented here. Alive-at-home and dead
founders make zero contribution to each class but stay in the denominator.

For each rotation, the paired (32,32,32) arm uses the **same physical site
label** for classification. There is no actually roomier site in uniform.
Relabeling uniform three times is not three new samples. Across its three
labels, every distinct fixed uniform endpoint appears exactly once in
each class. Both gates, every placement, and both ecologies are retained.
For each class, subtract exit-off from exit-on within a vector, difference
Neo minus comparator, subtract the paired uniform contrast, then average
the three rotations. All classes use the same 480 opening founders per
role/vector/gate when pooled (240 per ecology, 60 per block), not just
founders exposed to a specific class or those who moved.

## Pooled accounting

The table gives sums of count changes over three rotations in their own
paired uniform controls. Its exact denominator is **1,440 opening-founder
slots** (3 × 480), not 1,440 independently sampled people. Because every
exit-off class is zero in the archive, these also equal the gate contrasts.

| Origin regime or relative contrast | Roomier origin | Roomier destination | Neither | Total |
| --- | ---: | ---: | ---: | ---: |
| Neomonarchy | −19 | +15 | −17 | −21 |
| Resident vote | −8 | +19 | −6 | +5 |
| Hereditary rule | −2 | +17 | −5 | +10 |
| Neo minus resident vote | −11 | −4 | −11 | −26 |
| Neo minus hereditary | −17 | −2 | −12 | −31 |

The last two totals divided by 1,440 exactly reproduce Run 412’s
−13/720 and −31/1440 moderation. The roomier-destination contribution
is negative in those relative comparisons even though endpoints into that
site increased for every origin regime. Other classes contribute in different
directions in some subsets. For example, roomier destinations contributed
+2/720 to the Neo-minus-vote moderation in the abundant ecology, and
neither contributed +1/720 to Neo-minus-hereditary under constraint.

## Receipts and limits

The [archive-only report](../validation/regime_destination_admission_prospective/geometry_report.json)
retains the absolute class counts under both gates and all paired vectors,
and the exact decompositions pooled, by ecology, and for all eight blocks.
The [replayer](../validation/regime_destination_admission_prospective/geometry.py)
pins the existing trace and score, verifies the original validated trace and
published score, and checks partition sums against the official outcome in
each scope. It never constructs a world.

[Lean](../lean/ReceivingEndpointGeometry.lean) proves the three-way endpoint
partition, the uniform relabeling identity, and additivity of signed count
contrasts. It does not prove the simulated counts or validate the simulator.
The classes describe where simulated founders began and finished, not a
causal mechanism or mediation by relocation, and not whether particular
people shifted from one class to another. This adds no empirical calibration,
welfare result, or political regime ranking.

```sh
python3 -m validation.regime_destination_admission_prospective.geometry
python3 -m unittest discover -s empirical/tests -p test_receiving_endpoint_geometry.py -v
```
