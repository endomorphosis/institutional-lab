# Audited diversion requests crossed with the exit gate

## Design frozen before outcomes

This is a bounded counterfactual prototype using the integrated engine's actual action and transaction interfaces, with no external grants. `design.json` fixes development seeds 0 and 1, abundant/constrained environments, source physical site 0, and 12 ticks. Each initialized world is independently cloned four times. The factors are:

* A standing source-0 diversion request tagged to the **original executive**, versus no request. The request is set once using `set_actions`; it does not follow successors or retarget after death, movement or removal. Other sites receive empty actions.
* The integrated global `exit_enabled` gate off versus on. On still requires actual preferences, funding, household eligibility, destination admission and all other native checks. It is not guaranteed departure and is not a change only to source residents' exit opportunities.

Initial people, claims, resources and RNG states are inherited from one base; only the specified actions/gate differ. All ten RNG streams start equal; per-arm closing hashes retain subsequent divergence. Branches are persistent: no synchronized individual future shocks, forced histories or suppression of endogenous politics is assumed. Defaults, including effective audit, remain unchanged. A paid diversion may schedule the original executive's removal, so the treatment is the **whole audited request policy**, not diversion in the absence of consequences.

The engine pays one extra food unit only if the request's actor is the valid current executive at the source, governance is funded, and capped treasury cash remains after the stipend. Actual ledger rows verify fulfillment rather than treating a requested action as completed extraction.

## Outcomes and contrasts

Primary accounting outcomes are actual source-0 private taxes and direct stipend/diversion/dividend payments from source-0's bank over ticks 1–12. We separately retain all direct source-bank cash paid to the fixed original executive and to the fixed set of initial source claim beneficiaries. Those fixed identity cohorts can overlap; do not add them. Payments to successors appear in source-wide totals but not the original executive total. These measures exclude escrow allocation/release and receipts from other sites, are not total wealth, utility, dynasty payoffs or equity value, and include compensation/dividends rather than merely extraction gains. Closing treasury stock is contextual, not profit.

Fixed-founder actual meals and final survival include all initially living people, not only migrants or surviving recipients. Person-moves count events. No fiscal grants are present, so the exit toggle does not directly inject resources. Endogenous production, consumption, mortality, political changes and admission remain part of each policy path.

For each outcome, report request-minus-no-request separately with exit off and on. The interaction is `(request effect with exit) - (request effect without exit)`. This is a deterministic model policy contrast, not a natural indirect effect through migration or an estimated response in real governments.

## Results: an important first-stage limitation

| Environment | Seed | Exit gate | Actual diversion with request | Request effect on source tax | Request effect on original executive source cash | Request effect on founder meals |
|---|---:|---|---:|---:|---:|---:|
| abundant | 0 | off | 1 | 2 | -3 | -6 |
| abundant | 0 | on | 0 | 0 | 0 | 0 |
| abundant | 1 | off | 0 | 0 | 0 | 0 |
| abundant | 1 | on | 0 | 0 | 0 | 0 |
| constrained | 0 | off | 1 | 0 | 1 | -5 |
| constrained | 0 | on | 0 | 0 | 0 | 0 |
| constrained | 1 | off | 0 | 0 | 0 | 0 |
| constrained | 1 | on | 0 | 0 | 0 | 0 |

No requested diversion is actually paid in any of the four exit-on paths. Their request/no-request observable outcomes are identical. Only the two seed-0 exit-off paths pay one diversion unit. Seed-1 requests never pay in either gate condition. The no-request arms always pay zero diversions; exit-off arms always have zero moves. No cells or nulls were discarded and no post-result parameter tuning was used to force fulfillment.

The original executive's cash interaction is +3 in abundant seed 0 and −1 in constrained seed 0, with zero in both seed-1 cases. These mixed contrasts must not be called proof of deterrence or its failure: the request has no realized-extraction first stage in the exit-on arms. Even the positive interaction can arise because the audited request reduces that person's receipts in the exit-off arm, not because exit makes extraction more lucrative. A decision-maker is not optimizing this measured cash objective in the assay.

## Controls and limits

A separate constructed settlement test supplies a valid original executive and a declared current funded-governance event. With source bank 20, zero tax and cash cap 4, the actual settlement function pays one diversion unit and schedules audit removal. With bank at reserve 4, the same request pays zero. These are synthetic local interface controls, not additional population results or naturally generated governance histories. They establish that request dispatch works and cash availability matters; they do not repair the weak first stage in the retained paths.

This narrows the missing counterfactual identified by the [fiscal audit](MIGRATION_FISCAL_AUDIT.md), but does not complete an incentive test. A stronger design would need a clearly justified extraction treatment with actual fulfillment under both mobility conditions, explicit ex ante payoff/ownership assumptions and careful separation of audits, succession and endogenous exit. Retargeting successor executives or disabling audits would be a different treatment, not a silent fix. No such adjustment is made here. These are conditional simulator results, not empirical claims or a formal proof about Yarvin's theory.

## Reproduce

`python -m institutional_lab.diversion_exit_factorial` emits the report.
`python -m unittest discover -s tests -p test_diversion_exit_factorial.py -v` checks positive/no-cash settlement controls, audit scheduling, full replay, treatment fulfillment, exit gating and exact factorial contrasts. `make check` is the full gate.

## Sequenced positive-first-stage prototype

[The settled diversion and explicit relocation experiment](SETTLED_DIVERSION_EXIT.md) requires identical positive onset extraction before toggling a one-shot migration request. It reports actual movement and downstream cash with audits retained, under explicitly constructed preference evidence rather than a population-level automatic-exit claim.
