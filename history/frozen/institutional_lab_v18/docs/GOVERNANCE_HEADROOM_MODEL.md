# v0.16 prospective funded governance headroom

This is an additive synthetic physical-cost experiment, **not a comparison of
societies or a Yarvin test**. It is based on the audited v14 source, not a rewrite
of the frozen v15 panel. Both original trees remain untouched.

## Minimal executor contract

`CircularRecruitmentWorld(..., governance_enabled=True)` permits
`TickPlan(..., governance=(GovernanceAssignment(group, workers, food,
food_sources), ...))`. `workers` names nonempty whole shifts of living, mature,
nonhungry, nondisplaced, nonexcluded local adults. Every named shift is excluded
from harvest and machinery-token allocation. Care, governance and industry share
one duplicate-worker check. At most one governance assignment per site is accepted.

`food` is a nonnegative integer **additional activity consumption**, not a wage,
resident maintenance or owner dividend. Sources must sum exactly to that bill.
`None` denotes the site's society bank; a PID denotes an explicitly authorized
living donor in that society. All governance and industrial sources are aggregated
before commit; a private donor retains two food for the inherited ordinary meal.
Sources may be split; tomorrow's harvest is not present funding. The common fixture
assumes these authorizations externally: consent/tax rules are not modeled politics.

All care, governance and industry in a submitted plan commit atomically or none do.
Rejected plans reserve no shifts and consume no activity/process food. Normal
external delivered electricity still arrives and may spill, as under the inherited
resource kernel; that is not a charge for a rejected plan. `governance_request`
and `governance_committed` receipts, the separate `governance_activity` food outflow
and `governance_ledger` expose requested versus paid executor actions. The fixture
also records intended obligations that it omits before submission.

**Direct governance electricity/material charges are explicitly zero.** This is a
food-plus-labor reservation API, not a generic resource-expense API. Industry still
pays every exact material/electricity/food recipe. No administrative competence,
monitoring/detection, security or enforcement outcome is inferred from expenditure.
Adult meal maintenance is already paid once by the inherited population engine.

When the addon is off, no governance state/outflow/report field is added. The old
circular model/report identifier remains for byte-identical historical replay;
package version is0.16. An empty enabled plan adds diagnostics only and leaves RNG
and physical trajectories unchanged. The fully disabled circular factory still
returns the actual inherited `RecruitmentWorld`.

## Common hypothetical scenario and separately named planner

`validation/v16_headroom/common_fixture.py` provides
`neutral_headroom_feasible_subsets_v1` and `make_world`. All three sites use the
same technology and controller; inherited regime labels are identical and no
institution-specific bonus or action is introduced. Service5 is declared
**exogenously at initialization**, not purchased for free during a run and not an
empirical technology calibration. It retains four unit-mass machines, four-tick
lives, and initial refined1/scrap1, with total material6/site. It changes service
capacity to5/machine, cap20; operation costs1/10 electricity/token; recycling and
building cost one electricity/shift each; building consumes2 food. Delivery4
exactly funds20tokens plus the two replacement operations. No spare electricity
is claimed for additional governance devices. No endogenous generation is modeled.

The fixture uses72 residents across three24-person sites, staggered ages0..23,
ordinary birth/reproduction, capacity24, biomass400 with reserve400, initial
edible188/site including bank4. The initial104-unit food reallocation is the same
ledger-conserving setup as v14:100 biomass+4 bank, before any transition. No
post-initial food, people, material, machinery or discretionary electricity top-up
exists. Scope N remains nutrition-only child survival with optional costed care,
not mandatory developmental childcare.

Planner priority is feasible actual-parent care, funded governance, then a fixed
industrial bundle order: full recycle/build replacement, build, recycle, collection,
operation-only. Only due/expired machines are collected; old-input lags remain.
Service is throttled to available energy and remaining harvest-worker capacity.
Only ceiling(actual recipe labor) whole industrial shifts are reserved. Food is
quoted deterministically from a sufficient local donor, then bank, then split
above-meal donors/bank with joint reservations. An unavailable bundle does not
cancel an independently feasible care/governance/site obligation. Missing overhead,
replacement and useful actions are explicitly logged and cannot count as success.
The old v14 fixed controller is preserved, not silently improved retrospectively.

## Exact reference and development evidence

At the fixed20-adult reference,13 harvest+4 care+2 industry+1 governance exhaust
all20 shifts. Actual20 paid/allocated machine tokens produce gross72, effort13,
net59. Maintenance48+one ordinary birth4+fabrication2 leave5 before extra activity;
activityfood2 leaves3. This was verified through an actual seed0 first tick, not
only formula substitution. Original service3/cap12 yields gross64/net51 with the
same shifts, below the54 pre-activity obligations. No fixed adult/parent availability
or one-birth schedule is imposed on subsequent stochastic transitions.

The two seed0 development controls (fertility1/.65,120ticks each) both retain72
residents with360 ordinary births and360 maximum-age deaths. Every360 site-ticks
funds G1/F2, no plan rejection occurs, and post-initial people actually mature,
harvest and parent. Final edible1755/1764; final biomass424–428/site. Exact ledgers
and independent shift exclusion pass. All paid service was allocated, but24/16
dependent-child ticks lacked an eligible assigned parent; mandatory childcare is
therefore still not validated. These are **development observations, not
held-out replicates, a robustness result, or indefinite viability**. Full rows,
cohorts, controller decisions and receipts are retained in
`validation/v16_headroom/development_results/`.

All residual here is retained edible stock. There are no owners, claims,
distributions or residual-value controllers: potential headroom is not paid income.
A distribution is a transfer, not additional production; future controls must track
its actual recipient and later consumption without double counting.

See also [the narrowly scoped formal arithmetic and runtime bridge](GOVERNANCE_HEADROOM_FORMAL_SCOPE.md).

## Next gate

`validation/v16_headroom/PROTOCOL_DRAFT.md` proposes36 neutral480-tick worlds,
with16 core worlds and20 paired boundaries/zero-overhead controls. It is unrun and
not frozen. Parent review, independent audit and exact source/config/extractor
hash freeze must precede execution. Political mechanisms remain a later separately
specified stage under the user's conditional authorization. Passing this physical
cost gate would not prove or disprove a political theory.
