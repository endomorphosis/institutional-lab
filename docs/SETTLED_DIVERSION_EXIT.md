# Positive extraction and movement first stages in a sequenced experiment

The earlier [diversion-request factorial](DIVERSION_EXIT_FACTORIAL.md) paid no diversion in exit-enabled paths. This prospective constructed experiment requires **actual positive extraction before the mobility toggle is applied**, and verifies an actual relocation first stage. It does not select seeds after observing success.

## Protocol frozen before results

`design.json` fixes seed 0, abundant resources, source site 0, destination 1, one onset settlement and six subsequent ordinary ticks. The starting configuration uses ten founders per site, capacity 32, private tax 4, cash-distribution cap 4, maximum age 100, no births, conflict or resistance, and otherwise the inherited settings. Effective audits remain on. These settings deliberately differ from the prior population experiments; this is not their replication or a parameter search.

An observational subclass captures the actual engine state at tick 1 immediately before `_tax_and_settle`, after the inherited production, consumption and political phases have run. The captured object is then continued as the ordinary integrated class. Source and destination governance are naturally funded in this retained state. No money or food is injected and no treasury balance is manually topped up. The current qualified source executive is PID 5 (not the executive at initial tick 0).

Select the lowest-PID source singleton household other than the current executive, without inspecting outcomes: PID 0. Replace migration preference observations with two explicitly constructed matched-class rows, source consumption 2/stock change 0 and destination consumption 2/stock change 4. These are synthetic score inputs, not measured history. The ensuing explicit request must still pass the real payment, membership, governance, destination-capacity and funded-admission rules. The protocol does not search alternate households or seeds after a failed check.

Four clones share the same pre-settlement physical state and all RNG streams:

1. Set source diversion request off/on, tagged to PID 5; leave other actions empty.
2. Run **actual tax and cash settlement with exit disabled in every arm**, reconciling its adapter ledger. Record actual receipts and pending audit removal.
3. Only now set the exit gate off/on and submit one explicit PID-0 household request to site 1 with `require_advantage=True`. Record the actual result and food cost. This request is not a run of the population-wide automatic migration phase.
4. Clear the diversion request and disable further migration in every arm. Run six ordinary engine ticks (2–7), retaining audit/removal and all other endogenous state transitions.

The experiment deliberately resumes a captured sub-tick state rather than calling a second full tick-1 step: it does not repeat production or meals. Tick-1 preference observations are constructed rather than normal final observation rows. The completion is therefore a specified phase-sequenced intervention, not an unchanged automatic full-step path. All subsequent steps and conservation checks use the original engine.

## Manipulation checks and results

Both requested arms pay exactly **one source-bank diversion unit at onset**; both no-request arms pay zero. The complete retained post-settlement accounts/RNG/pending-removal/event digest is identical across gate settings within each request level, so the exit setting cannot affect earlier settlement. Both gate-on requests are accepted and spend one private food unit; both gate-off requests are rejected and spend zero. Onset migration consumes no RNG.

Both diversion arms schedule PID 5's removal and record actual audit removal at tick 2, replacing that executive with PID 8. Audit is a separate co-mechanism, not suppressed or attributed to exit. Per-tick executive identity, original executive survival, migrant status and closing RNG hashes are retained; later streams need not remain aligned.

The following totals cover onset tick 1 plus six follow-up ticks. They are actual **source-site** transfers, not aggregate three-site cash or equity value.

| Diversion request | One-shot exit gate | Source tax | Diversion | Stipends | Dividends | Source cash to fixed onset executive |
|---|---|---:|---:|---:|---:|---:|
| Off | Off | 178 | 0 | 7 | 0 | 2 |
| Off | On | 158 | 0 | 7 | 0 | 4 |
| On | Off | 180 | 1 | 7 | 0 | 3 |
| On | On | 161 | 1 | 7 | 0 | 4 |

The request effect on PID 5's source cash is +1 without the relocation and 0 with it. The interaction `(request effect with exit) - (request effect without exit)` is −1. Source-tax interaction is +1; diversion, stipend and dividend interactions are zero. Separate onset and follow-up totals reconcile exactly to the combined totals. Source cash to PID 5 includes actual stipend/diversion/dividend-type direct payments, not only the extracted unit; successors' stipends are excluded from that fixed-ID total.

A dry-cash control starts from the same prepared state, transfers source bank cash above reserve to an existing person (no resource injection), and disables tax collection for that local test. With only reserve cash, the same actual settlement request pays zero and schedules no audit removal. This is a constructed local qualification check, not a fifth population trajectory or a naturally observed treasury state.

## What this identifies, and does not

This fixes the earlier nonfulfillment problem in a deliberately narrow protocol: identical realized extraction at onset, followed by an actual constrained one-household relocation versus its denial. It measures a counterfactual interaction of the **audited one-time request** and the **specified relocation permission** for one constructed starting state. It does not model an executive choosing optimally after predicting the interaction, and it does not establish that automatic exit disciplines extraction.

The request is deliberately submitted, its preference evidence is constructed, subsequent migration is disabled, and only one household is considered. Exit is not an endogenous population response to this unit of diversion. The tax, audit, office succession, production and demographic paths remain endogenous, so the interaction is not a natural mediation effect through a lost taxpayer. Changing audit rules, retargeting successors or continuing migration would be different experiments. Actual source cash is neither lifetime utility, dynasty wealth, discounted future income nor a market equity price. There are no grants, but that alone does not identify net profits. No empirical or general incentive extrapolation follows from this single scenario.

## Reproduce

`python -m institutional_lab.settled_diversion_exit` emits the report. It fails closed if either realized first stage or settlement equality fails.

`python -m unittest discover -s tests -p test_settled_diversion_exit.py -v` checks full replay, positive/no-request/dry-cash controls, gate effects, actual audit removal, costs and exact cash/interaction reconciliation. `make check` is the aggregate gate.

## Explicit audit contrast

[The audit-rule factorial](SETTLED_AUDIT_FACTORIAL.md) holds the prepared state and positive first stages fixed, switches the existing diversion-removal rule, and separates fixed-executive cash components and timing. It preserves this original audit-on report exactly.
