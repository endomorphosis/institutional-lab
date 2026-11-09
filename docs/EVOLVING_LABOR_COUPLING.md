# Same labor marginals, different cross-resident dependence scenarios

Aggregate CPS transition marginals do not identify how two residents' next labor
states co-vary. Shared exit capacity makes that missing joint information relevant.
This separate assessment compares three exact conditional transport laws while
holding every marginal row, valuation belief, fiscal input and policy rule fixed.

`transport(first, second, coupling=...)` takes two exact E/U/N marginal rows:

- `independent`: cell probability p_i q_j.
- `common_uniform`: use the same uniform U for both cumulative-category maps.
- `antithetic_uniform`: use U for the first and 1−U for the second.

If category intervals are A_i and B_j, common-U cell mass is their overlap
length; antithetic mass overlaps A_i with the reflection of B_j. Exact row and
column sums reproduce the supplied marginals, including zero-probability cells.
All values are bounded exact integers/Fractions, unit-sum and nonnegative.
Marginal input bits are capped at 32 and transport results at 256.

The category order **E/U/N is nominal and arbitrary**, not an economic ordinal
ranking. Changing it can change quantile-coupled results. Antithetic is not claimed
to be uniquely “most negative,” nor are these three scenarios sharp uncertainty
bounds or extrema of an exit functional. No measured correlation is inferred.

## Full dynamic integration without changing the old default

`coupled_labor_distribution(..., coupling=...)` uses the shared evolving-exit
engine: current-state myopic policy update → simultaneous exits → labor transition
for survivors. When two survive, apply the declared exact transport; one survivor
uses its original marginal; outside residents never transition. Capacity remains
occupied. Current-state conditional joint draws are fresh each opportunity: there
is no separately persistent latent aggregate/resident shock or identified
serial/cross-person correlation structure.

The original `evolving_distribution` public signature, independent output metadata,
input hashes and retained report remain unchanged. A small internal engine refactor
avoids duplicated dynamics; independent arithmetic is still exact Fraction
arithmetic. New coupling metadata and hashes are confined to the new API/report.
The same two-resident/three-tick state and arithmetic bounds apply.

## Source-linked scenario results

At three opportunities with one shared slot:

| Coupling | P(initial owner 0 U resident moved) | P(initial owner 1 E resident moved) |
|---|---:|---:|
|Independent|.719240|.060830|
|Common uniform|.717738|.059847|
|Antithetic uniform|.721391|.063266|

With two slots, individual moved probabilities remain .737848 and .114401 across
these scenarios, while P(both moved) differs: about 7.2179% independent,
7.4664% common uniform and 6.7592% antithetic. This individual invariance is
specific to this ample-capacity, one-resident-per-owner fixture, not arbitrary
rosters. Two residents under one owner could interact. Preserving each labor-step
marginal does not guarantee unchanged downstream exit marginals under competition. In the initial HH, D-only-demand fixture, first- and
second-tick exit-count probabilities agree across couplings; labor occurs after
exit, and dependence affects subsequent joint incentives. Tests verify this
timing rather than applying shocks before policy choice.

These are conditional differences, not causal institutional effects or empirical
confidence intervals. Source-derived core transitions are empirical inputs, not
validated forecasts: prior development comparisons lost to persistence. The
fitted valuation table is held fixed. The one-source-month-per-policy-opportunity
clock is assumed, not estimated. Fiscal rewards, synthetic ownership, affordability,
demand, priority and noise remain stipulated; SHED is not used. Owner PV is not
resident welfare, and evolving current values do not imply fixed-PV conservation.

## Reproduction and tests

```
python -m empirical.v24.evolving_labor_coupling --output /tmp/coupling.json
python -m unittest discover -s tests -p 'test_evolving_labor*.py'
```

Retained report: `validation/evolving_labor_coupling/stress_assessment.json`.
The runner verifies sources and retains upstream hashes; overwrite and input-tree
outputs are rejected. Tests verify exact margins, known two-category transports,
independent interval-partition references, unmerged two-tick branch enumeration,
old independent full report reproduction, one-survivor equality, timing, canonical
resident alignment, malformed/budget guards, future-source invariance and CLI.
A reduced test result cap checks rejection without claiming ordinary valid
inputs exceed the configured bound. Prior report bytes/defaults are preserved.
No causal, calendar or whole-society validation or new Lean theorem is claimed.
