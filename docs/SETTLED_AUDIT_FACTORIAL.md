# Distinguishing the audit rule from the one-shot exit contrast

The [settled diversion experiment](SETTLED_DIVERSION_EXIT.md) had a −1 interaction in the onset executive's source cash. Both extraction arms also triggered removal. This extension tests the audit rule explicitly, instead of attributing the interaction to exit alone.

## Frozen design and implementation scope

Before computing results, `design.json` fixed the earlier seed, settings, captured state, household, constructed preference observations, onset sequence and six-tick follow-up. It adds only `audit_effective=False/True`, changed **after the common pre-settlement state is prepared**. Each condition has the same request × one-shot exit-gate four cells. No seed, horizon or household was retuned and no grants are introduced.

The integrated engine's active flag use schedules next-tick removal after a paid diversion in `_tax_and_settle`. Although the inherited claims-finance class also references the flag, integrated `_settle_residuals` disables that legacy settlement; it does not execute in this protocol. There is no separate changed audit fee, RNG draw, tax rate or diversion-payment amount. The flag remains at its assigned value through follow-up, but all requests are cleared after onset, so no later diversions are requested. Audit off does not freeze officeholding: ordinary endogenous politics, mortality and other authority transitions remain active.

The earlier evaluator now accepts an optional Boolean keyword, defaulting to the original audit-on behavior. Its default report remains byte-for-value identical to the retained previous JSON. No engine default or old report is changed. The new report embeds both protocols plus actual fixed-ID receipt components by tick and exact request/exit/audit contrasts.

## First stages and negative controls

Every request arm pays exactly one actual diversion unit at onset, regardless of audit or gate setting. No-request arms pay zero. Gate-on makes the explicit singleton request succeed for one private food unit; gate-off rejects it at zero cost in every audit/request condition. Actual onset receipt summaries and migration result objects are identical across audit settings. The gate is still toggled only **after settlement** and subsequently closed in all arms.

The no-request arms match exactly across audit settings, including retained observations, journal and closing RNG hashes. Only requested audit-on arms schedule and record the tick-2 removal of PID 5, replaced by PID 8. Requested audit-off arms have no audit-removal event, although ordinary office changes can still occur. Same initial RNG states do not guarantee the same later person-level shocks after endogenous divergence.

## Fixed onset executive cash and timing

Rows show source-bank cash paid to the fixed onset executive PID 5 over onset tick 1 and follow-up ticks 2–7. These are actual receipts, not source treasury stocks, successor income, utility or owner equity. Their sum consists here only of stipends and the one-time diversion; the recorded dividend/rebate components are zero.

| Audit rule | No request, exit off | No request, exit on | Request, exit off | Request, exit on | Request effect exit off | Request effect exit on | Exit × request interaction |
|---|---:|---:|---:|---:|---:|---:|---:|
| Inactive | 2 | 4 | 3 | 5 | +1 | +1 | 0 |
| Active | 2 | 4 | 3 | 4 | +1 | 0 | −1 |

The active-minus-inactive difference in exit × request interactions is −1. It is zero for source-wide diversion, stipend and dividend totals, and +1 for actual source tax. Source tax totals in the same four-cell order are `[178,158,179,159]` without audit and `[178,158,180,161]` with audit. There is no claim that the source tax difference is a direct taxpayer-loss effect.

In both requested exit-off arms, PID 5 receives onset stipend plus diversion (2 units), then one stipend at tick 4, totaling 3. In the requested exit-on arm without audit, additional stipends occur at ticks 2, 3 and 6 (total 5). With audit, additional stipends occur at ticks 4 and 5 (total 4). Thus the −1 cash difference reflects a changed receipt schedule and endogenous office path, not clawback of the initial extraction, a changed onset transfer, or simply one isolated missing payment. Full component/tick rows and office histories remain in the report.

## Conditional conclusion

For this fixed constructed state, the negative cash interaction found previously disappears when diversion-triggered audit removal is disabled. That establishes dependence of this **specified policy contrast** on the institutional audit rule. It does not establish that all effects are mediated solely by the recorded removal event, that exit generally deters extraction, or that an optimizing executive would change behavior. The flag changes subsequent state and office trajectories, not just an accounting label.

All earlier limitations remain: a captured mid-tick restart replaces normal tick-1 observations with constructed matched-class evidence; one particular household request is submitted explicitly; later migration is disabled; the government is not choosing an optimal request; and the horizon is finite. The audit factor is changed at onset, not a counterfactual audit regime operating throughout prior history. There is no population, empirical, welfare, dynasty-payoff or market-value inference. This is not a natural-mediation decomposition or a Lean proof of a political mechanism.

## Reproduce

`python -m institutional_lab.settled_audit_factorial` emits the new report.

`python -m unittest discover -s tests -p 'test_settled*.py' -v` checks the old default report, all eight arms, first-stage equality, no-request negative control, audit events, classified receipt timelines and exact interactions. `make check` runs the aggregate gate.

## Discounting and finite-horizon objectives

[The exact cash-timing analysis](DISCOUNTED_DIVERSION.md) shows that the zero undiscounted request increment is positive for every discount factor below one at the retained full horizon, while shorter prefixes can be negative. It analyzes the actual multi-payment timeline rather than assuming a single delayed loss or claiming an ex ante expectation.
