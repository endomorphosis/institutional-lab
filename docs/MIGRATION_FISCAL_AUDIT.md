# Migration and actual fiscal cash: an accounting audit

Movement alone is not a test of the claim that an owner's loss of future receipts disciplines extraction. This audit reconnects the recent mobility experiments to **actual recorded government cash transfers and stocks**, without inventing an equity price, profit measure or counterfactual tax-base loss.

## Frozen design and timing

Before outcomes, `design.json` fixed a replay of the three unchanged policies (no grant, finite readiness, lowest-private-stock) on development seeds 0 and 1 in both environments, 12 ticks, with the existing 120-unit escrow and 20-unit release cap for funded policies. These are previously inspected development paths, not a new holdout. No engine defaults or policy runners are edited. Observation and final RNG hashes, movement counts, release balances and external journals exactly match the retained preceding reports.

For each physical site and tick, record opening and closing bank stocks. Sum incoming and outgoing **actual adapter-journal transactions by cause**, and separately sum direct external grants to that bank. The remaining change is explicitly named `inherited_unclassified_net_stock_change`:

`closing = opening + direct bank grants + named adapter inflows - named adapter outflows + inherited unclassified net change`.

The inherited engine includes production, consumption, governance, deaths and other mechanisms outside the adapter journal's windows. This residual is a net measured stock change, not a fabricated balancing transfer, revenue, operating profit or a claim to classify those inherited mechanisms. Whole-world plus outside-escrow conservation is checked independently every tick. Site rows telescope exactly over 12 ticks.

Tax is the actual `explicit_private_tax` collection, not an assessment: only governance-funded sites collect the configured above-meal private-food tax. Tax settles **before this tick's migration**. Payer cells distinguish initial site (−1 means not an initial person), the receiving treasury, and whether that person completed any migration in an earlier tick. Returning migrants still have the prior-move flag. The flag does not mean continuously absent, a causal treatment or foregone origin revenue.

Actual person receipts distinguish executive stipend, executive diversion, cash dividend and claim-escrow release. Two fixed initial-ID cohorts, initial executives and initial claim beneficiaries, retain their identities through death or movement; deceased people receive no further direct payments. These cohorts can overlap, and their totals must not be added. The report also gives all recipients' receipts, including later successors. A cash dividend to a claimholder is not necessarily a ruler receipt; an executive stipend is compensation rather than inferred profit. Escrow allocation is a bank outflow, not a personal receipt until released.

## Recorded results

All columns are integer food units except person-move event counts. Taxes/receipts/closing bank below sum the three physical sites. Stipend and dividend columns include all actual recipients over the horizon, not just the fixed cohorts. Diversions and claim-escrow personal releases were zero in these paths. Direct bank grants exclude grants to private accounts.

| Environment | Seed | Policy | Person-moves | Actual tax | Direct bank grant | Stipend | Cash dividend | Closing banks | Tax from prior movers |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| abundant | 0 | no_grant | 24 | 143 | 0 | 21 | 44 | 14 | 53 |
| abundant | 0 | readiness | 35 | 148 | 28 | 23 | 40 | 9 | 61 |
| abundant | 0 | lowest_private_stock | 30 | 133 | 0 | 17 | 36 | 13 | 50 |
| abundant | 1 | no_grant | 13 | 109 | 0 | 20 | 40 | 9 | 21 |
| abundant | 1 | readiness | 40 | 172 | 21 | 26 | 52 | 14 | 86 |
| abundant | 1 | lowest_private_stock | 37 | 136 | 0 | 19 | 44 | 5 | 68 |
| constrained | 0 | no_grant | 20 | 106 | 0 | 13 | 24 | 1 | 33 |
| constrained | 0 | readiness | 36 | 117 | 27 | 15 | 24 | 1 | 49 |
| constrained | 0 | lowest_private_stock | 36 | 112 | 0 | 14 | 24 | 2 | 42 |
| constrained | 1 | no_grant | 26 | 100 | 0 | 13 | 40 | 5 | 29 |
| constrained | 1 | readiness | 30 | 110 | 17 | 14 | 40 | 3 | 52 |
| constrained | 1 | lowest_private_stock | 34 | 101 | 0 | 12 | 32 | 9 | 50 |

More movement does not mechanically imply lower aggregate fiscal receipts. Readiness versus no grant increases movement and actual collected tax in all four retained pairs. Aggregate stipends also increase; dividends fall, rise or tie. This does **not** show exit raises ruler payoff: the subsidy changes resources and endogenous histories, sites gain as well as lose taxpayers, controllers and recipients can change, and the original claim concerns counterfactual extraction incentives, not aggregate movement or taxes.

## What the mechanism audit identifies, and what remains missing

The measured mechanism includes an actual private-food tax to the current treasury and actual capped transfers from fungible bank cash. The retained tax cells identify tax paid by fixed initial-site cohorts to each treasury, while the receipt totals measure actual direct receipts to fixed initial officeholders/claim beneficiaries. We cannot identify their total lifetime wealth, utility, equity value, destination-independent contribution, or losses that would have occurred without a particular departure. Future government receipts and inherited production are not capitalized.

External grants never appear as direct executive/dividend receipts in this audit. That is a transaction classification, **not** removal of subsidy incidence: private grants can support later tax payments, bank grants can finance later distributions, and all food is fungible. Subtracting direct bank grants from closing balances would not isolate unsubsidized profit or the causal value of exit. Post-move tax cells likewise do not identify a lost origin-site counterfactual.

A clean incentive test still needs an explicitly defined extraction intervention and ex ante decision objective, matched initial ownership/claim continuity, and mobility counterfactuals with all fiscal effects accounted for. This audit does not change extraction, estimate natural mediation, claim a welfare ranking, or prove/disprove Yarvin's behavioral hypothesis. It is exact accounting of conditional simulator paths, neither empirical evidence about governments nor a Lean verification of the simulation.

## Reproduce

`python -m institutional_lab.migration_fiscal_audit` emits the compact report.
`python -m unittest discover -s tests -p test_migration_fiscal_audit.py -v` checks direct named flows, complete replay, frozen-path parity, per-tick and horizon rollforwards, tax-cell reconciliation and payout reconciliation. `make check` is the aggregate gate.

## Bounded extraction counterfactual prototype

[The audited diversion × exit-gate factorial](DIVERSION_EXIT_FACTORIAL.md) uses actual source cash transfers with no fiscal grants as the mobility toggle. It explicitly reports a weak realized-extraction first stage rather than calling unfulfilled requests evidence of deterrence.

For published statewide IRS data, see the [matched mover count and AGI comparison](IRS_STATE_INCOME_MIX.md). It preserves their separate units and shows why net counts cannot proxy for fiscal composition.
