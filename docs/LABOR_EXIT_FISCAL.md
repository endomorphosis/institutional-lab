# Expected fiscal flows, distinct from continuation valuations

This opt-in ledger adds exact **expected realized flows within the synthetic
model**, not observed government revenue. It separates immediate extraction
from subsequent state-specific net receipts. Existing continuation-PV outputs
remain decision proxies and are not counted again as cash.

## Within-opportunity timing and convention

At opportunity t=0,1,...:

1. Compute current myopic policy utilities using rolling or declining continuation
   values; revise one owner's policy under the same noisy-best-response rule.
2. Both owners whose **realized policy is D** collect the stipulated gain per
   **pre-exit current resident**, whether or not they were the selected reviser.
3. Realize simultaneous irreversible exits into persistent destination slots.
4. Labor states transition for survivors only. These survivors generate the
   stipulated **net state reward excluding extraction** for the next period.

Extraction is discounted by delta^t; next-period receipts by delta^(t+1). Thus
same-opportunity departing residents can generate extraction but never the
subsequent survivor reward. This ordering is explicit and hypothetical, not an
inference about actual taxation or collection feasibility. Empty owners receive
no gain or reward. At delta 0 only first-opportunity extraction remains; delta^0=1.

`fiscal_distribution(..., valuation_mode='rolling'|'declining', net_rewards=...,
discount=..., initial_horizon=...)` uses the same matrix/rewards/discount to form
myopic values and to label realized model flows. Net rewards must exclude the
separately supplied extraction component. Continuation values assume no further
exits and ignore future endogenous policy changes; they are not Bellman-optimal
planning values or predictions of the ledger total.

The exact ledger retains undiscounted expected gains and next-period rewards
by opportunity/owner, their discounted counterparts, component sums and combined
finite-window totals. **Terminal current continuation PV is excluded**. It remains
separately labeled in the model output and must not be added without an explicitly
specified terminal-value accounting convention. No destination benefit, resident
welfare or fixed-PV conservation claim is introduced.

## Source-linked comparison

The runner preserves initial U/E residents, fitted CPS evolution, rewards 6/1/2,
discount 19/20, gain 40 per current resident, noise 1/10 and HH. It compares capacities
0,1,2 under rolling 12 and declining 12→9 beliefs over three opportunities.
Capacity 0 is a modeled **blocked-exit** intervention: owners' policies respond
endogenously to unavailable exits. It is not a matched observed counterfactual
or a comparison conditioned on realized survivors.

Expected discounted owner 0/owner 1 totals in stipulated currency:

| Capacity | Owner 0 | Owner 1 |
|---:|---:|---:|
|0 (blocked)|85.043908|91.538528|
|1|33.286774|40.944606|
|2|32.449058|18.898974|

Rolling and declining modes produce the same ledger here because the retained
fixture crosses no best-response threshold when the horizon ages; terminal
valuation labels differ but are not in these totals. This result is conditional
accounting, not a causal claim that blocking exit raises real fiscal revenue or
welfare. Rewards, gain, joint fixture and behavior are stipulated, not estimated
from CPS; SHED is not used. Source-derived core transitions previously lost to
persistence in development forecast comparisons. One source-month transition per
policy opportunity remains an assumed clock bridge, not calendar calibration.

## Bounds, preservation and verification

At most two residents and three opportunities, initial horizon 0..12; declining
mode additionally requires ticks≤horizon. Exact input/reward/discount and derived
result budgets remain enforced at each accumulator update. Zero ticks returns an
empty zero ledger. Historical public APIs omit the optional accumulator and
reproduce their old output metadata/hashes/reports unchanged.

```
python -m empirical.v24.labor_exit_fiscal --output /tmp/fiscal.json
python -m unittest discover -s tests -p test_labor_exit_fiscal.py
```

Retained report: `validation/labor_exit_fiscal/stress_assessment.json`.
The runner verifies retained sources and refuses overwrite or input-tree output.
Tests independently enumerate tiny unmerged policy paths and their full flow
histories; check post-transition reward timing, departure exclusion, delta 0,
blocked-exit receipts, zero ticks, exact component sums, malformed inputs,
controlled reduced-budget failure, report/CLI reproduction and prior artifacts.
No old source/default/report, causal validation or Lean theorem is changed.
