# Does the incumbent's narrow fiscal loss survive a private-food audit?

The [native incentive assay](NATIVE_DIVERSION_INCENTIVES.md) found one case
where resident exit reversed the sign of the incumbent's **selected focal
fiscal payoff** from a one-unit diversion request. It did not establish that
the incumbent ended poorer. This replay tests the stronger interpretation by
following the first focal executive's **person ID**, including after any
office loss, migration or death. It does not condition on survival or office
at the endpoint and does not substitute a new executive.

The replay uses the same 96 matched contrasts: four seeds, two environments,
three fiscal caps, both exit gates and both title-reservation priorities.
Every arm retains the same rebate policy, with audits off, and runs seven
ticks. The treated arm requests one unit only in the first settlement. The
original focal incumbent is selected at that settlement's entry, before the
request can affect selection. Both arms must agree on that PID, the retained
pre-settlement state digest and its tick-one opening food. This remeasures
existing fixture paths; it is **not** an independent sample. As a cross-check,
replaying with the unmodified fiscal observer and summing its retained
observations and whole journal reproduces the stock decomposition for all
192 arms. The incumbent moves at least once in 78 arms and dies in none.

## What gets counted

For the fixed person, measure:

* All adapter journal entries on this account: credits in, debits out. The focal subset is
  direct focal dividends, stipend, diversion and rebate, less actual focal
  private tax. The remainder includes other issuers' direct transactions,
  mobility charges and escrow releases where present, by their journal causes.
* Actual meals, not offered or assumed meals; mortality after eating does not
  erase that tick's consumption.
* Opening and closing physical food, and a snapshot when native settlement
  begins. The post-snapshot stock change must match the journal exactly and
  the endpoint must agree with the engine's own person observation.
* One signed **nonjournal, nonmeal** amount: opening-to-settlement stock
  change, less the pre-settlement journal, plus the observed meal. This is a
  measured net residual, not a gross-receipt series. Do not label it harvest,
  care, political extraction, mortality transfer, welfare, or a particular
  causal channel without further instrumentation.

Thus final minus initial food is focal cash plus all other adapter flows plus
the nonjournal/nonmeal balance minus meals. Opening stocks match, so the
same equality holds for treatment contrasts. The checked Lean statements show
net changes telescope and when a fiscal loss can coexist with a stock gain;
they do not prove that these simulation trajectories describe the real world.

## The narrow result does not extend to terminal private stock

Cap 5, **no claim-block protection**; numbers are request-minus-no-request
totals across eight matched starts at each gate. Food, fiscal transfers and
meals all use the model's food unit.

| Exit gate | Focal fiscal cash | Other adapter flow | Nonjournal nonmeal | Meals eaten | Terminal private food | Survivors |
|---|---:|---:|---:|---:|---:|---:|
| Closed | +8 | 0 | −1 | 0 | +7 | 0 |
| Open | −22 | +40 | +42 | +2 | +58 | 0 |

With exit open, the +40 comprises 36 fewer units of other issuers' actual
private taxes and four fewer units of movement fees paid by these incumbents.
Five of eight pairs have both negative focal cash and positive terminal food.
Across all eight, terminal stock rises in seven and ties in one; there is no
survival difference. Protecting the block at cap 5 blocks the diversion
request and leaves all reported pair contrasts zero. See the full pinned
[report](../validation/native_incumbent_stock/report.json) for higher caps and pair-level results.

The open-minus-closed request effect is therefore −30 for focal cash but +51
for terminal stock in this fixture. Exit constrains one narrow payment measure,
but this comparison is **not** a successful sign reversal in the incumbent's
eventual private food. The cap-5 closed/open contrast also does not study
learned strategy, status or authority value, expected utility, repeated
discretionary diversion, or real-world welfare. Terminal stock and meals are
different outcomes; neither is the incumbent's full payoff.

Replay: `python -m validation.native_incumbent_stock.assay`.
