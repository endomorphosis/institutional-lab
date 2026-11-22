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

## Fixed-resident welfare readout

The [measurement protocol](../validation/settled_resident_exit/protocol.md)
adds a readout to the exact same eight paths, not a new trial. All 30 people
alive in the common pre-settlement state stay in the comparison, including
the mover and those who die. The six follow-up ticks use actual observed meal
units and terminal personal food. The constructed tick-1 migration preference
rows are excluded from resident outcomes. Source-executive cash remains a
different outcome and still includes onset.

| Audit | Diversion request | Exit off/on: meal units | Exit off/on: living at end | Exit on vs off: gain / tie / loss at discount 1 |
|---|---|---:|---:|---:|
| Off | Off | 325 / 331 | 26 / 26 | 11 / 7 / 12 |
| Off | On | 325 / 331 | 26 / 26 | 11 / 7 / 12 |
| On | Off | 325 / 331 | 26 / 26 | 11 / 7 / 12 |
| On | On | 324 / 330 | 26 / 26 | 12 / 6 / 12 |

The resident value in the last column adds one quarter of terminal food to
actual follow-up meals. In every pair, the total goes up by 5 under this
convention, but 12 people score lower. With a 19/20 per-tick discount, total
value still rises and 12 people still score lower in every pair. The mover
has six full meals either way and ends with 37–40 more food units when the
move is allowed. The aggregate survivor count hides an identity change: PID 5
dies in the closed paths and lives in the open paths; PID 7 does the reverse.
Neither the move nor the benefit to the mover establishes that other residents
benefit or that a gain in the total is a Pareto improvement.

The audit-on executive cash interaction is −1, but the fixed-resident
interaction is zero in aggregate meal units and undiscounted value. Under the
19/20 discount, the resident value interaction is small and positive
(267501/3200000): timing and the distribution of outcomes matter. These receipt
and welfare measures do not identify each other. The readout values neither
the full wealth of an owner nor the full welfare of a resident. No behavioral
exit response, empirical tradeoff, regime ranking or Lean theorem is inferred
from this single previously inspected, constructed state.

A fair follow-up would freeze an untouched set of initial states and pair
owner-appointed, resident-elected and hereditary authority on the same menus,
resources, information and search budget, with fixed-action controls. Require
actual settlement, applications and admission/accounting checks before
interpreting incentives. Retain fixed-ID outcomes for movers and nonmovers,
resident and owner distributions separately, survival as its own outcome, and
results for the no-move and weak-first-stage cells. This is a proposed next
design, not validation or a claim that the three selectors are comparable yet.

Reproduce: `python3 -m validation.settled_resident_exit.assay` and
`python3 -m validation.settled_resident_exit.independent_review`. The latter
checks all eight timelines against raw premeal food budgets and person states.
The [individual rows](../validation/settled_resident_exit/report.json) preserve
site of origin, terminal location, living openings, meal amounts and values.

## Prospective simulated-state panel

The next [fixed design](../validation/settled_resident_panel/design.json)
selected eight previously unused seeds (410–417) before running this assay
in abundant and constrained environments. All 16 openings qualified. All
128 trajectories (16 openings × two audit settings × four request/exit cells)
had the designed positive first stages: one actual unit paid per request,
and an accepted explicit move for one food unit in each open-gate cell.
The design retains nonfulfillment rather than replacing households or states;
a separate high-fee control confirms a rejected move is kept.

| Environment | Paired gate contrasts | Total value rose | Total value fell | Total rose but somebody lost | Same survival count, different people |
|---|---:|---:|---:|---:|---:|
| Abundant | 32 | 17 | 15 | 17 | 7 |
| Constrained | 32 | 17 | 15 | 17 | 12 |

The signs and gain-with-loss counts agree at both declared discounts. An
aggregate improvement with at least one resident losing recurs beyond the
pilot, but the pilot's positive aggregate sign does not: every positive
comparison had at least one loser and 30 of 64 comparisons had lower aggregate
value. Four abundant and three constrained openings had a positive total
in all four comparisons; three abundant and two constrained had a negative
total in all four. This variation is lost if the four cells sharing an
opening are treated as independent data points. Neither the seeds nor the
openings represent a sample of real jurisdictions.

The same one-shot move is permitted after settlement in both request levels,
with constructed preference inputs. The panel measures counterfactual
consequences of that move, **not** whether extraction triggers migration or
whether an optimizing controller anticipates the outcomes. The audit and
request interactions, executive receipts and resident distributions are
reported separately. No general welfare ranking or empirical effect follows.

Reproduce with `python -m validation.settled_resident_panel.assay`.
The [panel artifact](../validation/settled_resident_panel/report.json) keeps
every setting and arm. `python -m validation.settled_resident_panel.independent_review`
cross-checks 32 arms from four openings by reading raw premeal budgets and
terminal states.

## Automatic exit with native observations

The [native phase design](../validation/native_diversion_exit/design.json)
removes the constructed preference rows and explicit single-household request.
On four new seeds (520–523) in each environment, the same native controller
runs seven full steps. The only requested diversion is the first settlement,
paid at site 0. When exit is enabled, every migration phase uses ordinary
observed meals and stock change, the matched-class scoring rule, and actual
admission and payment. Initial people stay in the welfare readout. All 64 cells
are retained; all 32 assigned diversion requests paid exactly one unit. The
no-request negative controls are identical across audit settings, and the
retained onset checks match before settlement and before the audit can remove
anyone.

| Environment | Audit | Additional source departures, tick 1 | Additional arrivals, tick 1 | Additional source departures, ticks 1–7 | Additional arrivals, ticks 1–7 |
|---|---|---:|---:|---:|---:|
| Abundant | Off | −1 | +4 | +3 | +4 |
| Abundant | On | −1 | +4 | −3 | −2 |
| Constrained | Off | −1 | +4 | +4 | +3 |
| Constrained | On | −1 | +4 | +2 | −1 |

Values are request minus no request **with exit enabled**, summed across the
four seeds per row. Each person crossing counts as a movement event; over seven
ticks a person can move more than once. Both immediate departures and arrivals
are needed: the first settlement induced no increase in source departures in
any opening and admitted four additional arrivals per environment before audit
removal. The net change is not a mere count of people fleeing. Over seven ticks,
departures increase in some settings and decrease in others. Group averages,
cash settlement, admission, audit and later institutional/demographic states
can all transmit effects; the reported contrasts do not identify separate
causal channels.

With audit off, the undiscounted request increment in receipts to the original
source executive is +1 in every closed-gate cell and +1 to +4 in the matched
open-gate cells. With audit on and exit enabled it is −3, 0, −2 and +1 by seed
in both environments. These are actual bank-to-person transfers; they are not a
controller's expected payoff, owner profit, claim valuation, or total welfare.
An optimizing choice or a response to other, especially more salient, policies
would require a separate test. The two environments share seed values, and
audit variants share initial states. The table is not statistical inference or
new evidence about real jurisdictions.

Reproduce with `python -m validation.native_diversion_exit.assay`.
The [cell records](../validation/native_diversion_exit/report.json) include
matched receipt hashes, rejected routes, actual origin/destination and IDs,
movement expenses, meals, survival and executive cash by tick.
`python -m validation.native_diversion_exit.independent_review` checks 32
arms by reading physical locations before and after the native phase and
separately totaling actual transfers.

### Why the first automatic response did not resemble flight

An [onset-only crossed replay](../validation/diversion_signal_swap/protocol.md)
separates the actual settlement state from the stock-change value supplied to
the migration score. For the same eight openings, run actual no-diversion and
diversion settlements under each of the two observed stock inputs. Meals,
class labels, household queue, payment and admission stay native. Replacing
the recorded stock observation never changes actual private or public balances.

In every opening only one score input changed: the site-0 executive's
observed stock change rose by one unit. The executive was classified as an
executive and claimholder in all eight opening observations. A different
movement occurred in six openings (three seed values in both environments).
In all six, crossing the stock signal reproduced the **entire** factual
movement change, including exact household/routes, under either physical
settlement state. Holding the signal fixed while changing physical settlement
never changed the first-phase flows in these openings. For seeds 521 and 522,
one household was newly admitted to site 0 and another switched its
destination from site 1 to site 0. In seed 523, the site-0 executive's
departure did not occur. Seed 520 was unchanged.

This isolates a feature of the simulator's matching rule: an executive's
increased private stock can make a site look more attractive to the matching
class, even when the extra unit is a public-to-private transfer. It does not
show that admission or liquidity are generally irrelevant, or that real
households value rulers' gain as a sign of the destination's appeal. Later
effects, audit, and other measures of resident welfare are outside this
first-phase diagnostic.

Reproduce with `python -m validation.diversion_signal_swap.assay`.
The [routes and balance receipts](../validation/diversion_signal_swap/report.json)
are cross-checked in all 16 off-diagonal cells by a separate score adapter and
direct inspection of actual household locations.
