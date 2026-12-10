# Institutional Lab

One current development monorepo for auditable institutional, ecological, evolutionary and game-theoretic simulations.

**Software: 0.26.0. Latest completed historical scientific assay: v0.18.** The restored [integrated society engine](docs/INTEGRATED_SOCIETY.md) remains synthetic research integration, not empirical human calibration or an ESS verdict. Separate empirically anchored components now cover [demography](docs/EMPIRICAL_DEMOGRAPHY.md), [migration/household/income baselines](docs/EMPIRICAL_SOCIETY.md), and [CPS labor transitions](empirical/v22/README.md). These components do not calibrate or replace the integrated society engine's mechanisms. CPS labor states are not joined to ACS households or demographic age states. **Causal whole-society validity remains false.**

## Start here

```sh
# Python 3.10 or later; the simulation package has no third-party Python dependencies.
python3 -m pip install -e .
institutional-lab capabilities
institutional-lab capabilities --json
institutional-lab --help
institutional-lab integrated --config examples/integrated_config.json --ticks 8 --output run.json
# Separate demographic component; source directory required (not bundled in wheel).
institutional-lab empirical-demography --profile empirical/v20 --months 12 --output runs/demography.json
# Standalone source workflows, not new legacy-CLI subcommands.
python3 -m institutional_lab.empirical_society --output runs/empirical-baseline.json
python3 -m institutional_lab.empirical_society --retrospective --output runs/society-retrospective.json
python3 -m empirical.v22.evaluate --output runs/labor-retrospective.json
```

Without installation, use `python3 -m institutional_lab.cli` in place of `institutional-lab` from this checkout. Editable installation is the supported full-monorepo development workflow. The Python wheel contains the simulation package, not a bundled Lean compiler, native toolchain, empirical workspaces or historical datasets.

## Current code, directly browsable

- [`institutional_lab/`](institutional_lab/): the single supported Python package and CLI, including the retained historical model capabilities.
- [`tests/`](tests/): current regression, invariant, integration and parity tests.
- [`native/`](native/): bounded native kernel and training checks. Native coverage is not equivalent to every Python model feature.
- [`lean/`](lean/) and [`formal_boundaries/`](formal_boundaries/): pinned Lean proofs, exact arithmetic checks and explicit limits on interpretation.
- [`empirical/`](empirical/): separate observed-data and published-aggregate checks. These do not calibrate every simulation parameter.
- [`validation/`](validation/): current experiment/audit tooling and required input fixtures; executing a new study requires a new protocol and output location.
- [`examples/`](examples/) and [`docs/`](docs/): examples, model documentation and usage.
- [`history/frozen/`](history/frozen/): immutable reference code and evidence needed to reproduce historical comparisons. These are not competing active package versions.

See the [capability catalog](docs/FEATURES.md), [migration guide](docs/MONOREPO_MIGRATION.md), and [historical version index](history/VERSION_INDEX.md).

The [split-custody arrears model](docs/SPLIT_CUSTODY_ARREARS.md)
adds an opt-in standing payment ledger with inclusive deadlines and
explicit priority. Equal closing cash and aggregate paid amounts can
conceal different recoverable claims. It changes no engine defaults.

The [expiring-offer experiment](docs/EXPIRING_EXIT_OFFER.md) holds three jurisdictions and two possible destinations fixed. Whether a fallback stays live until the preferred offer arrives can change exit and reverse the incumbent's incentive in either direction, depending on signed net losses. This is a separate synthetic test.

A [fallback-reservation follow-up](docs/EXIT_HOLD_DISPLACEMENT.md) adds a second prospective mover and a fixed destination seat. A provisional hold helps its holder but can lower total departures if the next applicant’s deadline passes before release. The French admissions example supplies a procedural precedent, not a displacement estimate.

## Empirical component scope

The [2025 Parcoursup offer-clock audit](docs/PARCOURSUP_OFFER_CLOCK.md) uses 14,252 formation rows to separate when eventual choices were offered from how soon all candidates received offers. Formation-level margins force overlap between phase labels and calendar timing that pooled totals hide. No linked displacement or registration outcome is inferred. The [aid-status timing follow-up](docs/PARCOURSUP_AID_TIMING.md) shows that the same margins leave the direction of the group timing gap unidentified. The [cohort audit](docs/PARCOURSUP_COHORT_BRIDGE.md) finds no same-label capacity deficits but does not infer a linked take-up rate.

The [Medicaid appeal remedy audit](docs/MEDICAID_APPEAL_REMEDY.md) bounds favorable rulings for previously authorized service interruptions from public plan-level margins. It does not infer whether care was restored.

The [FDIC resolution-clock audit](docs/FDIC_RESOLUTION_CLOCK.md) shows why a terminal private-acquisition code does not establish an immediate private successor or voluntary depositor exit. The [bid comparability audit](docs/FDIC_BID_COMPARABILITY.md) shows how the public discount ranking changes when displayed asset purchases and bid terms are screened separately; it does not reconstruct the FDIC cost test. The [dividend deadline audit](docs/FDIC_DIVIDEND_DEADLINE.md) separates posted recovery rates from spendable cash at a replacement deadline. The [insured-access coverage audit](docs/FDIC_ACCESS_COVERAGE.md) distinguishes first-access targets from counting people and their covered balances at a deadline.

The [Commons oath-clock audit](docs/COMMONS_OATH_CLOCK.md) separates vacancy, writ motion, poll and authority to participate in Chamber proceedings; a common 46-day gap contains no intervening sitting dates. The [division-envelope audit](docs/COMMONS_DIVISION_ENVELOPE.md) checks those successors' recorded votes and separates participation from a fixed-count pivot.

The [House agenda-threshold audit](docs/HOUSE_AGENDA_THRESHOLD.md) records a successor’s pivotal 218th petition signature, actual calendar entry, and two nonpivotal floor ballots. Later passage used suspension, not discharge.

The [House discharge-execution audit](docs/HOUSE_DISCHARGE_EXECUTION.md) follows an exercised discharge petition through notice, discharge, separate rule adoption and House passage. It links the signers to three distinct voting coalitions without treating a reached threshold as a completed outcome.

The [closed House discharge cohort](docs/HOUSE_DISCHARGE_COHORT.md) counts all 20 filings in the 118th House and separates two calendar entries, two same-bill passages under suspension, and zero recorded direct completions. A Lean witness shows why pooled passage cannot identify the route.

The [matched agenda override assay](docs/MATCHED_AGENDA_OVERRIDE.md) compares centralized scheduling with executable and nominal overrides, separating a qualified coalition, an actual vote, and on-time service in the same synthetic worlds.

The [H.R. 82 payment delivery audit](docs/HR82_PAYMENT_DELIVERY.md) follows the same suspension-passed bill through enactment and aggregate SSA payment reports, without treating retroactive benefit months, people paid, payments sent, or receipt as interchangeable.

The [shared agenda service assay](docs/AGENDA_SERVICE_CAPACITY.md) separates earlier eligibility from actual appointments and tests whether one resident's faster service displaces another's under a fixed regional cap.

The [Oregon Medicaid lottery audit](docs/OREGON_LOTTERY_COVERAGE.md) separates selection, enrollment, later coverage and linked household spillovers, without reading them as treatment appointments. The [linked emergency-use audit](docs/OREGON_LOTTERY_ED.md) separates people served, raw encounters and capped regression outcomes. The [NHS clock-episode fixture](docs/NHS_RTT_CLOCK_EPISODE.md) shows how a waiting-time metric can move with unchanged care dates. The [NHS stock-flow audit](docs/NHS_RTT_STOCK_FLOW.md) reconciles two published months without counting balancing adjustments as care. The [NHS reporting-scope audit](docs/NHS_RTT_SCOPE_SHIFT.md) separates an observed change of frame from the direction of a like-for-like waiting-list trend. The [Medicare Part D reassignment audit](docs/PARTD_REASSIGNMENT.md) distinguishes active and automatic plan changes from issuer departures. The [rail operator transfer audit](docs/RAIL_TRANSFER.md) separates operating-control dates from cancellation-reporting windows and scoring. The [Wisconsin open-enrollment aid audit](docs/WI_OPEN_ENROLLMENT.md) compares service-switch headcounts with both funds' reconciliation entries. The [attendance-funding clock assay](docs/ATTENDANCE_FUNDING_EXIT.md) models when a rolling funding rule exposes an incumbent to the same departure.

A [matched audit of California LCFF certifications](docs/LCFF_AID_VINTAGES.md)
checks whether ordinary net state aid moves with funded attendance or total entitlement.
The source-linked review is separate from simulator calibration.

The [Senate authority-basis audit](docs/SENATE_AUTHORITY_BASIS.md) distinguishes a changed officeholder from a changed basis of authority. Appointment and election can occur in sequence for the same person, with identical office-coverage counts.

The [historical succession forecast audit](docs/SUCCESSION_LABEL_TRANSPORT.md) separates transport across polities from transport across eras. The archival primogeniture label improves average held-out-polity scores, but alternative deposition codings reverse the forward comparison for 1600–1699. No default turnover rate is changed.

A [named two-crown succession case](docs/SUCCESSION_JAMES_LINEAGE.md) links the archive to the England and Scotland records of James's loss of office. Omitting both office spells preserves the forward coding reversal by reign but removes it under equal polity weights.

The demographic component also supports [separate gross immigration and emigration scenarios](docs/gross_international_migration.md), retaining arrival/departure accounting even when net migration is zero. These are explicit assumed inputs, not gross flows inferred from Census net totals or a calibrated migration mechanism.

The separate [residential mobility observation layer](empirical/residential_mobility/OBSERVATION.md)
records explicit calendar/residence endpoints. Its [replicate evaluator](empirical/residential_mobility/EVALUATION.md#independent-replicate-summary)
reports equally weighted run discrepancies and conditional Monte Carlo variability,
not independence of recurring person-observations. The integrated engine remains
household-only and cannot pass the national ACS observation-coverage gate.

The [prior-year mobility baseline](docs/RESIDENTIAL_MOBILITY_TEMPORAL.md) now fits
descriptive age-specific endpoint shares from official 2023 ACS data and compares
them with the already-inspected 2024 table. Mean within-age total variation is
0.390% versus 5.500% for an age-blind prior baseline under 2024 age weights, but
the pooled national metric slightly favors the age-blind baseline. Both results
and all count MOEs are retained. This is retrospective aggregate evidence, not a
calibrated migration hazard, policy effect, demographic fairness finding or holdout.

The [all-state mobility comparison](docs/RESIDENTIAL_MOBILITY_GEOGRAPHIC.md)
tests the same prior-year approach across all 50 states plus DC and 15 ages.
State-specific age profiles reduce population-weighted within-cell TV from
2.117% to 1.065%, but national age profiles win in eight states under each
reported loss, with different losing-state sets. National pooling reverses the
apparent advantage. This is retrospective endpoint-composition evidence, not
an institutional ranking, a geographic holdout or a migration-hazard estimate.

A [prior-transition mobility calibration](docs/RESIDENTIAL_MOBILITY_SHRINKAGE.md)
fits one state/national blending weight using 2022→2023, then transfers it
unchanged to 2023→2024. The 89.1% state-weight blend lowers population-weighted
excess Brier 7.31% versus state-age alone, but loses in 12 states and still loses
to simpler national models after pooling. This is retrospective aggregate
predictive calibration, not an untouched holdout or calibration of a movement
mechanism, institution or the integrated society engine.

The v0.20 starter target is **provisional U.S. national**, not a universal human model. Default empirical table forcing initializes July 2024 population estimates and holds 2024 period rates fixed, with no migration. Projection counts are calculated expected masses, **not observed calendar-year totals or official forecasts**. A three-coefficient fertility curve is available only through an explicitly selected fitted profile. In already-inspected 2025 retrospective assessment, it **fails to beat 2024 age-profile persistence** (weighted RMSE 4.055 versus 2.414 births per 1,000 female-years). Table forcing remains default.

See the [CLI/profile guide](docs/EMPIRICAL_DEMOGRAPHY.md), [source manifest](empirical/v20/source_manifest.json), [calibration scope](empirical/v20/CALIBRATION_SCOPE.md), [parameter registry](empirical/v20/PARAMETER_REGISTRY.json), and [bounded numerical acceptance report](validation/empirical_demography/acceptance.json). Economic, political, mating, cultural and inherited behavioral mechanisms remain empirically unidentified. Numerical convergence is not empirical uncertainty or whole-society validation.

The [UK Commons recall audit](docs/UK_RECALL_SIGNING.md) separates statutory signatures, postal verification, and early termination after resignation. In two completed 2023 petitions neither observed channel could clear the threshold alone when the remaining signatures are held fixed. This is not a behavioral response or a regime comparison.

The [San Francisco same-card recall audit](docs/SF2021_RECALL_CVR.md) checks aggregate overlap bounds against certified 2021 cast-vote records. More than half of valid replacement votes also recorded a No on removal. Separate candidate overlaps differ sharply despite near-equal totals; this is a city-specific measurement check, not a causal or regime comparison.

The [El Dorado comparison](docs/EL_DORADO_2021_RECALL_CVR.md) checks the same ballot rules in a second county. Certified margins alone rule out transferring the San Francisco share of replacement ballots also voting No; county records measure the gap.

The [appeal-delivery clock assay](docs/APPEAL_DELIVERY_CLOCK.md) holds a favorable order fixed while varying whether actual service can arrive before an outside offer expires. In the matched model, quicker remedies can strengthen or weaken the incumbent’s incentive to restrain. No empirical rates or engine defaults change.

The [timely exit bridge assay](docs/EXIT_GUARANTOR_CLOCK.md) shows that the same individual self-funding rates can support different incumbent choices when a first departure unlocks a second. This is a synthetic joint-liquidity boundary, not a new calibration.

The [SHED liquidity audit](docs/SHED_LIQUIDITY.md) links adults’ separate responses about hypothetical borrowing and help during actual bill trouble. The two measures have similar margins but contrast at the individual level; neither supplies paired-mover calibration.

The [holding-deposit refund clock](docs/REFUND_CLOCK.md) separates compliant mailing from spendable cash at a fallback offer deadline, and tests when the difference removes the modeled discipline from exit. This is a statutory mechanism and synthetic boundary case, not an estimate of actual refund or move times.

The [SHED two-wave panel audit](docs/SHED_PANEL.md) checks whether an earlier stated borrowing option identifies later reports of family or friend help. It compares prior and concurrent answers on the same routed cohort without treating either response as a relocation funding rate.

The [endogenous holding-deposit choice assay](docs/HOLD_CHOICE.md) tests when bypassing an uncertain offer avoids a liquidity bottleneck and when delay still changes the extraction incentive. It is a synthetic mechanism test, not evidence on actual household moves.

The [FedRAMP export reuse audit](docs/FEDRAMP_REUSE.md) separates record flags, expiration clocks and grouped agency keys. The results are descriptive bounds on recorded timestamps, not findings of valid use, costs or policy effectiveness.
The [five-export follow-up](docs/FEDRAMP_REUSE_PANEL.md) separates clock-driven loss of recorded timestamp witnesses from changes in the register itself.
The [NYC move-in deadline audit](docs/NYC_AHS_DEADLINE.md) separates a conditional ranking in reported complete cases from nonidentified rankings across all placements.
The [CityFHEPS hold-payment clock](docs/CITYFHEPS_HOLD.md) separates a financeable hold, a signed lease, an actual move, and a collected refund.
The [USPTO reopening clock](docs/PATENT_REOPEN_CLOCK.md) checks when a historical payment stops being a valid clock trigger.
The [NHS transfer-fallback diagnostic](docs/NHS_TRANSFER_FALLBACK.md) separates requests, moves and improved options at matched offers.

The [NHS transfer funnel](docs/NHS_TRANSFER_FUNNEL.md) separates requests, identified capacity and accepted offers; its headroom bounds are mechanical, not estimated intervention effects.
The [NHS wait-band diagnostic](docs/NHS_RTT_AGE_BANDS.md) bounds a national pathway denominator without equating it with a local transfer-eligible patient cohort.
The [NHS matched-coverage comparison](docs/NHS_RESOLUTION_ALLOCATION.md) separates guaranteed, possible and uniform-selection outcomes with take-up unobserved.
The [exit-priority signal experiment](docs/EXIT_PRIORITY_SIGNAL.md) distinguishes equal classifier accuracy from equal extraction incentives and linked exits in the fixed admission fixture.
The [Archigos score-coarsening audit](docs/ARCHIGOS_SCORE_COARSENING.md) separates forecasting exit timing, category, and whether a leader spell has ended.
The [exit-only Archigos comparison](docs/ARCHIGOS_EXIT_ONLY.md) scores category forecasts conditional on exit and bounds the changing cohort denominator.
The [linked SHED savings-readiness audit](docs/SHED_READINESS.md) separates net stability from individual transitions and bounds the ambiguous savings band.
The [priority audit](docs/PRIORITY_AUDIT.md) shows why selective exit records cannot identify the sign of a different rule's payoff.
The [Gujarat penalty-stage benchmark](docs/GUJARAT_PENALTY_RISK_SETS.md) separates survivor-only punishment rates, original-cohort exposure and unique-chain reach.
The [UK recall replacement benchmark](docs/UK_RECALL_REPLACEMENT.md) distinguishes threshold victories from resignations, personal turnover and party transitions.
The [Gervais recall joint-support benchmark](docs/GERVAIS_RECALL_JOINT.md) bounds overlapping Yes votes from four recall margins without assuming a common bloc.
The [mayor–council recall alignment benchmark](docs/GERVAIS_RECALL_ALIGNMENT.md) shows that the same margins allow opposite signs of cross-office support.
The [NHS adaptive allocation experiment](docs/NHS_ADAPTIVE_ALLOCATION.md) separates response learning from finite-pool depletion using equal action budgets. The [feedback timing stress test](docs/NHS_FEEDBACK_DELAY.md) isolates the effect of getting the previous result one choice later. The [GAO appeal-clock comparison](docs/BLACK_LUNG_APPEAL_CLOCK.md) shows why consecutive cumulative medians with changing cohorts do not identify paired waits. The [GAO appeal-disposition audit](docs/BLACK_LUNG_APPEAL_DISPOSITION.md) distinguishes two-way decision changes from the net approval rate. The [MSPB case-mix comparison](docs/MSPB_APPEAL_CASE_MIX.md) distinguishes changes in the types of appeals from changes in dispositions within those types.

The [shared review queue assay](docs/APPEAL_REVIEW_PRIORITY.md) tests how a fixed allocation of remedy slots changes exit and extraction incentives for two equally meritorious claimants. Equal total remedies can hide who receives them.

The [randomized counsel-offer endpoint audit](docs/COUNSEL_POSSESSION.md) separates court possession orders from coded possession at the end of a dispute and rejects mismatched intake scopes.

The [village plebiscite robustness audit](docs/PLEBISCITE_ROBUSTNESS.md) separates project choice and reported appraisal, and shows what changes between regressions when their paired errors are unknown. The [available project-type audit](docs/PLEBISCITE_AGENDA.md) shows why even a known mean menu difference need not reveal which group's menu was narrower more often.

### Household, income and labor boundaries
The [Smartcards payment covariance audit](docs/SMARTCARD_PAYMENT_COVARIANCE.md) distinguishes official payment and reported receipt, and checks when a reported gap is compatible with a common paired design.
The [Smartcards deadline audit](docs/SMARTCARD_PAYMENT_DEADLINE.md) checks why published delay averages do not identify timely receipt when weekly median delays differ.
The [Smartcards paid-by-interview audit](docs/SMARTCARD_PAID_YET_WEIGHTS.md) separates payment-weighted survey status from receipt frequency by count.
The [receipt calibration preflight](docs/RECEIPT_CALIBRATION_GATE.md) rejects mismatched cohorts, outcomes and clocks before descriptive checking, without fitting any model parameter.
The [Smartcards day-14 coverage audit](docs/SMARTCARD_DAY14_COVERAGE.md) maps public survey metadata and keeps missing or same-day unpaid follow-up unresolved; no empirical deadline rate is yet verified.
The [NHS invoice-weight audit](docs/NHS_INVOICE_WEIGHTS.md) separates the share of paid invoices meeting their target from the share of money; for NHS invoices the year-on-year comparison changes direction.
The [CCRB charge-to-discipline audit](docs/CCRB_CHARGE_ENFORCEMENT.md) separates serving charges from reported discipline and shows that pending results can reverse the resolved-case ordering.
The [standby-exit notice test](docs/STANDBY_EXIT_NOTICE.md) keeps physical seats fixed and separates receiving utilization from completed exits and signed accountability.
The [protected fallback test](docs/PROTECTED_EXIT_FALLBACK.md) adds a third resident and asks who can still exit when a reserved seat is reoffered.
The [Parcoursup reoffer-clock audit](docs/PARCOURSUP_REOFFER_CLOCK.md) checks public metadata and shows why matching two dated lists does not establish a reoffer latency.
The [partial reoffer bounds](docs/PARTIAL_REOFFER_BOUNDS.md) allow unreused releases and offers without a predecessor, and reject incomplete deadline follow-up.
The [dispatch authority test](docs/DISPATCH_AUTHORITY.md) lets the origin or receiving host fund timely reoffers and separates cash on hand from expected processing cost.
The [voucher administration fee check](docs/PORTABILITY_ADMIN_FEE.md) separates the published default fee schedule, recorded inter-agency receipts, and actual processing costs.
The [voucher billing workload audit](docs/PORTIN_BILLING_WORKLOAD.md) shows why a historical mixed workload does not identify recurring billing cost per unit-month.
The [voucher receipt posting audit](docs/PORTIN_RECEIPT_POSTING.md) separates bulk cleared cash, postings in the two ledgers, and attribution to a specific claim.
The [voucher funding transfer audit](docs/PORTIN_LEGACY_TRANSFER.md) separates transferred authority, old claim recovery, and cash available by a new payment deadline.
- [Port-in billing change notices](docs/PORT_IN_NOTICE_DELTA.md): distinguish changed reimbursement authority from cleared cash, including late increases, future offsets, and missing period linkage.
- [Mobility funding routes](docs/MOBILITY_FUNDING_ROUTES.md): compare who pays, administers, and inspects the same cross-county voucher move under billing, absorption, and a reciprocal agreement; keep the signed design separate from synthetic cash tests.
The [joint funding and exit test](docs/JOINT_CLEARING_EXIT.md) holds expected departures fixed while changing whether two destinations clear by the same deadline.
The [wage-remedy recipient audit](docs/FLSA_RECIPIENT_OVERLAP.md) separates published back wages from distinct recipient reach. Conditional integer bounds expose how much the result depends on treating four reported categories as exhaustive; neither assumption is an identified enforcement parameter.
The [SNAP audit-frame benchmark](docs/SNAP_QC_FRAME_DIRECTIONS.md) keeps payment accuracy and errors in negative actions separate. Their published year-to-year directions diverged in 25 of 53 jurisdictions; the comparison does not identify shared denominators or a regime effect.
The [Portland ranked-choice replay](docs/PORTLAND_RCV_MAJORITY.md) separates transfers, inactive ballots, and the moving majority threshold in a certified single-winner contest. A continuing-ballot majority need not be a majority of opening votes; the fixed-tally comparison does not rerun the election under a different rule.

The v0.21 baseline connects explicit migration mass to demographic projection, while retaining ACS household/income marginals and a measured 640-cell PUMS household-weighted size/type/income joint. Optional household closure is static reweighting, not household formation or income mobility. PUMS household-weighted roster slots differ from person-weighted household residents by **−5,768,986**; the discrepancy is not forced into household sizes. The restricted income curve predicts only **1.199% below $10,000 versus 5.133% observed**. Prior-migration population projection misses its retrospective endpoint by about **566,008**, worse than the simple prior-change reference (**515,847**). Observed income shares remain default; target-period migration reconstruction uses outcome information.

The v0.22 constant monthly E/U/N matrix is fitted to **2022–2023** BLS CPS estimates. It loses **all five reported aggregate 2024 comparisons**, including recursive closed-stock MAE **554.370 versus 376.361 thousand persons/state-month**. Scope-conditioned reconstruction is not forecasting. Revised current-vintage seasonally adjusted survey estimates are not independent individual histories, and the external scope account is not a fourth social state. See the [retained assessment](validation/empirical_labor/retrospective.json) and [labor source/measurement guide](empirical/v22/README.md). Unfavorable benchmarks are retained, not tuned away.

An opt-in [recency-weighted labor model](empirical/v22/README.md#opt-in-recency-weighted-development-model) now updates transition estimates using strictly prior-month flows. Its already-inspected 2024 development assessment improves conditional flow error, but still loses stock prediction to persistence and probability error to the last-month matrix. It does not replace the fixed model or establish a holdout, causal mechanism or demographic coupling.

The [transition Brier diagnostic](docs/TRANSITION_BRIER_DIAGNOSTIC.md) also reports retrospective realized core-flow-weighted scores alongside equal-row and origin-stock-weighted scores. The pooled-mass and equal-month summaries are distinct, and the outcome-dependent weights do not enter predictions. These are comparisons against inspected, revised aggregate survey flows, not individual validation or causal evidence.

A [matched online-blend evaluation](docs/ONLINE_BLEND_BRIER.md) now gives the unchanged learned blend the same Brier weightings as its pooled, lagged and identity baselines. The blend remains slightly worse than lagged under equal-row scoring, but has lower stock-weighted and realized-core-weighted scores in this inspected development sample. The reversal comes from evaluation weights, not refitting or new validation evidence.

A [frozen-prediction influence diagnostic](docs/BLEND_INFLUENCE_DIAGNOSTIC.md) finds that omitting one of the 24 evaluation months changes the equal-row blend-versus-lagged ordering in 9 cases, while the stock- and realized-core-weighted orderings remain unchanged under all 24 omissions. This is sample sensitivity, not retraining, a confidence interval or new validation.

A [contiguous-block influence diagnostic](docs/BLEND_BLOCK_INFLUENCE.md) shows that this single-month stability does not extend to longer periods: all three stock/core-weighted blend advantages over lagged reverse for 2 of 19 six-month omissions and 5 of 13 twelve-month omissions. All blocks, baselines and weightings are retained, with predictions and training histories frozen. Overlapping-block counts are descriptive sensitivity, not independent trials or new validation.

A [labor-origin diagnostic](docs/BLEND_ORIGIN_DIAGNOSTIC.md) disaggregates the same frozen comparisons: the blend's favorable stock-weighted score masks a higher mean error than lagged for U origins in this inspected sample. Labor states are not demographic groups, and this is not a fairness or holdout validation.

A [destination-residual diagnostic](docs/BLEND_RESIDUAL_DIAGNOSTIC.md) traces that U-origin difference to the U-to-U cell. The blend underpredicts its observed conditional share by 1.054 percentage points on average, versus 0.255 for lagged; larger squared mean residuals outweigh lower centered error variation. All states, destinations and baselines remain visible. This exact equal-month decomposition changes no prediction and establishes neither individual calibration nor demographic fairness.

A [fixed-bin residual diagnostic](docs/BLEND_RELIABILITY_BINS.md) retains all methods and transition cells and shows how opposite discrepancies can cancel across forecast levels. Its sparse, retrospective bins do not establish calibration or demographic fairness.

The [common-reference-bin comparison](docs/BLEND_REFERENCE_BINS.md) describes paired frozen-forecast errors on identical months within each lagged-probability bin, with exact reconciliation and no new validation claim.

A [matched logarithmic-score diagnostic](docs/ONLINE_BLEND_LOG_SCORE.md) retains the same frozen forecasts and reports a reversal of the equal-row Brier ranking: the blend has lower log loss than lagged. This is scoring-rule sensitivity on inspected aggregate development data, not new validation. Identity's infinite transition log loss is explicit and does not invalidate stock persistence.

The separate [forecast-packet workflow](docs/FORECAST_PACKET.md) freezes the unchanged four one-month methods from an explicit origin-only history and scores a later, separately supplied target month. It rejects future rows and altered packets, binds scoring to a separately retained file digest, and keeps transition Brier/log scores distinct from stock-share error. This prepares an auditable forecast-and-score process; content hashes and demonstrations on inspected data do not prove prospective issuance or establish held-out validation.

The [complete-panel evaluator](docs/FORECAST_PANEL.md) declares a consecutive monthly calendar and requires every frozen packet and target outcome before returning a summary. It keeps equal-month and pooled-core scoring separate, retains infinite log losses and all baselines, and rejects missing or mismatched endpoints. Complete coverage within a declared plan prevents silent omissions, but does not prove prospective commitment or prevent retrospective choice of that plan.

The opt-in [duration-dependent labor model](docs/DURATION_LABOR.md) also accepts a stipulated distribution of initial spell ages in a separate API. It tracks first-exit risk, destinations and cumulative incidence by fixed initial-age group, distinguishing current risk from initial-mass conditioning. It also tracks first-exit destinations jointly with later endpoint states and separately tracks uninterrupted first-destination spells by fixed entry cohort and their competing exits both pooled and by entry cohort, retaining the first destination through returns and repeat departures. These ages and hazards are assumptions, not estimates from aggregate CPS flows.

A separate [duration-calibration compatibility diagnostic](docs/DURATION_CALIBRATION_DIAGNOSTIC.md) measures whether a stipulated age mix reproduces the pooled Jan2022–Dec2023 CPS table. Keeping the pooled row at age one while changing age-two exit odds generally breaks that match. Two constructed schedules can also match the same table exactly under the same age mix yet imply different two-step first-exit survival. Propagating those schedules under a stipulated initial state mix also shows how their later conditional rows and aggregate shares can diverge. This is an exploratory accounting check, not estimated durations or external validation.

The [renewal-equilibrium extension](docs/STATIONARY_DURATION_LABOR.md) derives spell-age mixtures from stipulated schedules with a constant infinite tail. Two constructed schedules can retain the same stationary aggregate transition rows, state shares, one-step flows and mean spell lengths while their duration variances and prevalent-spell survival differ. Equilibrium therefore does not resolve duration non-identification; neither observed stationarity nor empirical duration calibration is established.

The [duration-identification bounds](docs/DURATION_IDENTIFICATION.md) quantify sharp prevalent first-exit survival regions from a stipulated stationary exit rate. Without further duration assumptions, upper endpoints beyond one step can be unattained suprema; explicit hard duration caps narrow the regions and have exact attaining distributions. These are conditional model identification bounds, not empirical uncertainty intervals or measured duration estimates.

The [finite-curve identification extension](docs/DURATION_CURVE_IDENTIFICATION.md) checks whether a complete stipulated survival prefix can come from one stationary renewal model, recovers identified short-spell probabilities, and constructs exact compatible laws and sharp next-step bounds. Individually allowed survival values can still fail joint compatibility, including under a hard duration cap. Its retained examples are synthetic, not measured duration data or empirical validation.

The [duration-moment bounds](docs/DURATION_MOMENT_IDENTIFICATION.md) show that matching an entire finite survival prefix and mean new-spell length can still leave duration variance and expected prevalent first-exit wait unbounded. Optional hard caps yield sharp finite ranges with compatible witnesses; finite follow-up alone is not a duration cap. These are synthetic conditional identification results, not measured persistence, demographic fairness or empirical calibration.

The separate [duration occupation-count API](docs/DURATION_LABOR.md#cumulative-occupation-count-distribution) gives the exact distribution, covariance and marginal tails of cumulative E/U/N periods, including returns. Equal expected state-periods can hide different cumulative exposure risks; these are probabilities under stipulated inputs, not observed population variability or empirical uncertainty.

Its opt-in [endpoint-conditioned extension](docs/DURATION_LABOR.md#occupation-counts-conditioned-on-endpoint-state) retains the joint count/endpoint law and exposure distributions among paths ending in each state. Even identical count distributions and endpoint shares can hide opposite endpoint-specific exposure patterns. Impossible endpoints have null conditional outputs; conditioning is not a causal intervention or empirical selection correction.

The separate [cumulative-exposure first-passage API](docs/DURATION_LABOR.md#first-passage-to-a-cumulative-occupation-threshold) reports when a chosen number of E, U or N periods is first accumulated, including returns, with exact hit probabilities, conditional hazards and explicit finite-window censoring. Matching final occupation counts and endpoints need not imply matching exposure timing. Restricted waiting periods and the mean among paths that hit are reported separately; neither extrapolates beyond the stipulated window.

Its opt-in [endpoint-conditioned first-passage extension](docs/DURATION_LABOR.md#first-passage-times-conditioned-on-endpoint-state) retains the joint first-hit time and endpoint law, continuing transitions after hits. Identical first-passage and endpoint marginals can conceal opposite endpoint-specific hit probabilities. Conditional histories include finite-window censoring, use nulls for impossible endpoints, and condition on future state rather than estimating prospective or causal hazards.

The separate [joint cumulative-exposure first-passage API](docs/DURATION_LABOR.md#joint-first-passage-times-for-two-cumulative-exposures) retains both first-hit times for two distinct E/U/N thresholds on the same path, including paired finite-window censoring. Even identical single-threshold timing and endpoint laws can hide opposite associations between the two exposures. Exact marginal histories, both-hit probabilities and explicitly conditioned comparisons remain stipulated model outputs, not empirical evidence or causal estimates.

The component guides and evidence include historical recovery limitations from their original component-only preparation. The full legacy source and CLI are restored in this checkout; that restoration neither changes the evidence nor establishes a full-check pass. `make check` below is the aggregate validation command. The older component-only checker excludes legacy CLI tests and is not a substitute.

Offline source checks (no source refresh or new scientific trial):

```sh
python3 -c 'from empirical.v21.ingest import build_targets; build_targets()'
python3 empirical/v21/pums/verify.py
python3 empirical/v22/fetch_sources.py --verify
```

## Exit-discipline test (0.23)

The [v23 protocol](docs/v23/EXIT_DISCIPLINE_PROTOCOL.md) tests a narrow condition in Yarvin's exit-competition argument. [Official-table savings-capacity bounds](empirical/v23/README.md) constrain explicitly assumed relocation scenarios; they do not identify actual willingness, admission or migration. A three-jurisdiction assay includes favorable and adverse owner-incentive cases and a frozen sensitivity grid. The unknown-response comparator retains a zero lower bound on actual exits.

[Lean results](docs/EXIT_DISCIPLINE_FORMAL_SCOPE.md) prove conditional finite-resident bounds and counterexamples. They do not prove real-world causality, regime superiority, or refinement of the separate Python expected-mass assay. This increment uses Lean and exact Python scenarios, not new PufferLib political training. The existing native PufferLib callbacks remain a separate mine-only engineering component.

```sh
python3 -m empirical.v23.ingest --verify
python3 validation/empirical_exit/run_checks.py --help
```

The opt-in [bilateral policy-competition game](docs/BILATERAL_POLICY_COMPETITION.md)
makes both receiving jurisdictions active policy setters. A constructed example
has both mutual restraint and mutual extraction as strict pure equilibria despite
feasible individual exit; changing only the receiving owner's value of newcomers
makes restraint the unique pure equilibrium. All unilateral incentives and pure
equilibria are retained. These are synthetic one-period outcomes, not estimated
migration, mixed-equilibrium selection, causal regime rankings or new empirical
validation.

The separate [complete mixed-policy solver](docs/POLICY_MIXED_EQUILIBRIA.md)
retains every independent mixed and pure Nash equilibrium, including degenerate
continua. The reciprocal example also has a mixed equilibrium with each ruler
extracting with probability 1/3; at zero financial exposure and private bias,
every probability pair is an equilibrium. These are conditional expected-utility
solutions, not selection rules, observed frequencies, dynamic stability or new
empirical evidence. Existing pure-only reports remain unchanged.

The opt-in [correlated-policy solver](docs/POLICY_CORRELATED_EQUILIBRIA.md)
retains the full set of joint policy lotteries supported by private ruler
recommendations, represented by all exact vertices and their convex hull. It
also reports each owner's and each resident's own attainable expected-value
range. A trusted recommendation device is assumed, not implemented or selected;
these are conditional model possibilities, not observed coordination or new
empirical evidence.

The opt-in [repeated-policy analysis](docs/POLICY_REPEATED_GAME.md) adds exact
patience ranges for constant policies with credible pure-Nash reversion. In the
constructed valuable-incoming-resident case, joint extraction can be sustained
with restraint reversion when both rulers' discounts are at least 1/4, despite
unique one-period restraint. Other plans have upper patience bounds because a
lucrative punishment can reward deviation. This is an explicitly reset episode
game with public perfect monitoring, not persistent resident/fiscal dynamics,
empirical evidence, equilibrium selection or a new Lean theorem.


The separate [public-signal extension](docs/POLICY_PUBLIC_SIGNAL.md) allows false
alarms and missed deviations. In the same constructed extraction plan, a 1/10
false-alarm probability and 4/5 deviation-alarm probability raise the patience
threshold from 1/4 to 1/3; weaker but still informative monitoring can make the
plan infeasible at every allowed discount. Positive false alarms also cause
almost-sure eventual reversion under obedience. Monitoring rates are stipulated,
not estimated, and all candidate plans remain visible without selection.


The separate [public-forgiveness extension](docs/POLICY_FORGIVING_SIGNAL.md)
lets punishment end through an action-independent public recovery coin. In the
same noisy-monitoring extraction example, mean five-episode punishment raises
the patience threshold from 1/3 to 5/14, but restores recurring extraction with
long-run episode share 2/3 under obedience. Each resident's own episode average
is retained separately. These are conditional reset-game possibilities, not
estimated regime durations, persistent populations or a new Lean proof.

The opt-in [persistent-resident trajectory model](docs/BILATERAL_RESIDENT_DYNAMICS.md)
carries individual locations and moving funds across supplied bilateral policy
paths, allowing return moves and empty jurisdictions. Exhausted funds can block
later preferred exits, and reordering identical policies can change the final
population even under the same final restraint policy. Owner accounts use
explicit per-period receipts, not repeated future PV. These are stipulated,
myopic path simulations, not solved dynamic equilibria or empirical calibration.

The opt-in [finite-horizon policy solver](docs/BILATERAL_DYNAMIC_POLICY.md)
lets both owners anticipate those persistent locations and moving funds. Exact
backward induction solves every reachable public state, selecting pure policies
by a disclosed order or the unique interior mixed equilibrium when no pure one
exists. A retained example switches from restraint at a one-period horizon to
extraction at a three-period horizon; changing continuation selection changes
that result. Residents remain myopic. This is one selected owner-game equilibrium,
not the full dynamic equilibrium set, empirical evidence or a new Lean theorem.

The separate [forward-looking resident planner](docs/BILATERAL_RESIDENT_PLANNING.md)
optimizes each person's migration under a known supplied policy path, persistent
moving funds and explicitly nonbinding admission. Constructed cases show both
foregoing an immediately beneficial exit and paying a current utility loss to
gain later. It retains tied optima and an exact same-person myopic-regret
comparison. Owners' policies are exogenous here: this does not combine the two
solvers into a joint owner-resident equilibrium or add empirical calibration.

The bounded [joint policy and migration game](docs/BILATERAL_JOINT_POLICY.md)
now solves one selected finite-horizon equilibrium of two owners and **exactly
one** optimizing resident. Resident migration changes future owner incentives;
all policy and feasible resident deviations are evaluated. This is a constructed
three-player game, not a multi-household equilibrium, empirical calibration,
causal ranking or new Lean proof. Explicit resident and owner tie selectors
remain substantive assumptions.

The [two-resident joint admission game](docs/BILATERAL_JOINT_RESIDENTS.md) now
allows simultaneous strategic applications under binding quotas. Both owners and
both residents anticipate future equilibrium behavior. A retained two-period
example shows a rejected application changing the other resident's incentive to
accept a current utility loss; removing the quota changes the initial owner
policy equilibrium. This is one selected, bounded four-player equilibrium with
stipulated priorities, not empirical calibration, a full equilibrium
correspondence, endogenous admission policy or a new Lean proof.

The opt-in [joint terminal distribution audit](docs/BILATERAL_JOINT_DISTRIBUTION.md)
now follows that selected equilibrium forward, retaining joint locations and
moving funds rather than assuming independent resident outcomes. In one
constructed mixed-policy case, both residents finish together with probability
one despite each having a nontrivial location marginal. Exact per-person
application, rejection, spending and payoff accounts reconcile with backward
induction. These are conditional model risks, not measured migration uncertainty
or a fairness ranking.

The separate [individual utility-risk audit](docs/BILATERAL_JOINT_UTILITY.md)
retains cumulative discounted payoff distributions when histories reach the same
terminal locations and funds. Exact per-person marginal laws, variances,
quantiles and lower-tail means expose risks hidden by expected payoffs, without
adding interpersonal welfare weights or changing equilibrium behavior. These
remain stipulated model outcomes, not calibrated human well-being or a fairness
verdict.

## Ruler-preference frontier (0.24)

The [exact preference model](docs/RULER_PREFERENCE_FRONTIER.md) extends exit discipline with the decision-maker's financial exposure, separate private/social/competitive benefits and governance penalties. A [Lean module](docs/BIASED_RULER_FORMAL_SCOPE.md) proves conditional thresholds, bounded-preference guarantees, finite-deterrence limits and exit-feedback reversal. These are two-action incentive results, not a proof that every monarchy fails or a full repeated-game equilibrium analysis.

The [evidence guide](docs/RULER_BIAS_EVIDENCE.md) distinguishes biological kin selection and greenbeards from hypothesized social preferences, and shareholder control from hired executives. No preference coefficients are estimated from SHED or ethnic labels. Existing empirical records remain unchanged.

```sh
python3 validation/ruler_preferences/run_checks.py --output runs/ruler-preferences.json
```

## Credible executive enforcement (0.25)

Legal authorization is distinct from actual control. The new [opt-in executive bridge](docs/ENDOGENOUS_EXECUTIVE_ENFORCEMENT.md), enabled with `IntegratedConfig(endogenous_enforcement=True)`, routes both inherited executive-sanction paths through funded executor decisions, while historical defaults remain unchanged. Configure actual existing actors with `world.configure_enforcement(...)`; a flag alone does not supply willing enforcers. Executors may refuse, install a distinct nominee, or seize office themselves. Recorded choices are conditional best responses, not whole-world equilibria.

The [exact subgame](validation/enforcement_game/README.md) separately enumerates pure Nash and subgame-perfect equilibria, including off-path abuse and capture. [Lean scope](docs/CREDIBLE_ENFORCEMENT_FORMAL_SCOPE.md) and [primary evidence](docs/ENDOGENOUS_ENFORCEMENT_EVIDENCE.md) distinguish credible enforcement from assumed lawfulness, societal persistence and evolutionary stability. Taxes, borders, force effectiveness, coalition formation and other listed mechanisms are not all endogenous or empirically calibrated.

```sh
python3 -m validation.enforcement_game.run_validation
```

## Security coalition participation (0.26)

The [coalition extension](docs/COALITION_ENFORCEMENT.md) removes the single-pivotal-enforcer assumption for configured sites. Two or three existing actors independently choose whether to spend their own available resources supporting lawful replacement, supporting a declared capture claimant, or standing down. The optional `world.configure_security_coalition(...)` interface requires the existing executive-enforcement mode; it does not change the historical defaults or the v25 single-executor path.

The [joint readiness diagnostic](docs/COALITION_READINESS.md) separates individual capability rates from joint capacity and actual equilibrium selection. A [frozen outcome-support audit](docs/COALITION_OUTCOME_SUPPORT.md) distinguishes possible from selected lawful replacement without rerunning the worlds. A [historical appointment observer](docs/KOREA_APPOINTMENT_OBSERVER.md) separately records a legal finding, an acting-office transition, and eventual execution. A separate [historical incident-overlap benchmark](docs/ERCOT_INCIDENT_OVERLAP.md) compares pooled and day-conditioned readiness analogues without fitting political parameters.

The [review-deadline fixture](docs/REVIEW_DEADLINE.md) separates a corrected final balance from essential service missed while a review was pending. The [Part 212 regulatory fixtures](docs/PROTECTED_BALANCE_FIXTURES.md) separately test automated account access and notice without assuming actual collection. A [month-boundary comparison](docs/LOOKBACK_DISAGREEMENT.md) preserves conflicting Oregon lookback instructions alongside the federal calculation. The [historical arrears benchmark](docs/OCSS_ARREARS_REACH.md) separates payment reach, cash flow and outstanding balances. The separate [PJAC benchmark](docs/PJAC_ASSIGNMENT_BENCHMARK.md) records randomized effects of an assigned case-review procedure without attributing them to contempt filings alone.

The exact model retains all pure continuation equilibria, tests restricted ruler SPE and reports strictly improving joint deviations. Some identical material conditions support both strict cooperation and strict refusal equilibria. Choosing one in an integrated trajectory is a disclosed scenario convention, not evidence that coordination or bargaining is solved. No-pure-equilibrium cases remain explicitly unresolved. This coalition slice has no asset seizures; the prior single-executor feature remains available separately.

## Verify the checkout

Python, Bash, a C11 compiler and **Lean 4.19.0** are required for the aggregate check. Put the pinned Lean tools on PATH, then run:

```sh
make check
```

The earlier integrated 0.19.0 checkout passed **1,074 Python tests**, native sanitizer/differential checks, and both Lean layers, including **20 new conditional ledger theorems and 28 regression examples**. See its [release verification](validation/integrated_development/RELEASE_VALIDATION.json) and [integrated engine guide](docs/INTEGRATED_SOCIETY.md); this is a historical verification record, not a claim about the current checkout. Its 15 development trajectories all pass numerical checks; two original positive-event coverage targets remain explicitly unmet and are covered by separate targeted contracts. Local checks are not empirical model validation.

The check verifies retained historical bytes and runs current Python, native and formal tests. It does **not** rerun consumed scientific trials, recoveries or held-out experiments. Component commands are `make python-test`, `make native-test`, `make lean-test`, `make verify-history`, and `make historical-tools-test`. The last runs bounded v15 development/preflight tests, not its held-out study.

## Features versus supported combinations

The package retains resource accounting, renewable/nonrenewable resources, governance, mobility, fairness/tag cooperation, conflict, strategic commitments, gene–culture abstractions, resistance, reproductive ecology, recruitment, circular resources, household exit and institutional incentives.

The preserved v17/v18 InstitutionalMechanismWorld still enforces its bounded-assay exclusions. The new IntegratedSocietyWorld composes the rich layers with different, explicit treasury-cash, authority, fiscal-feedback and admission contracts. Do not transplant old assay conclusions into the new engine or assume every historical optimizer/technology has become interchangeable. See the integrated guide and capability catalog for exact boundaries.

Inherited dispositions and signals are hypothetical model variables, not identified human ethnic genes. Formal proofs establish the stated mathematical/software properties under their assumptions, not empirical truth of the full human-society model.

## Historical evidence and large data

You do not need to extract release ZIPs to browse or develop the current software. Current source and required regression fixtures are ordinary files in this repository. Legacy fixed-seed experiment launchers are replay/exploration tools, not fresh-study attestations; see the migration guide. Frozen historical source maps and audit seals remain separately verified under `history/frozen/`.

Large generated trajectories and raw research datasets are not duplicated into Git. The [artifact inventory](history/RELEASE_ASSETS.json) and [coverage record](history/COVERAGE.md) describe available evidence and genuine recovery limits. Prior archive uploads are incomplete; do not infer remote availability from an inventory filename. Historical failed/superseded attempts remain documented and are not pooled as independent observations.

The latest v0.18 assay and its limits are preserved in the [frozen release documentation](history/frozen/institutional_lab_v18/docs/v18_release/). The standalone Self-Enforcing Exit project is a separate repository, not an implicit dependency of this simulator.

## Licensing and publication

No new open-source license has been selected. Preserve third-party notices and empirical source attribution. The intended repository remains private. There is no automatically executing CI workflow in this consolidation; `make check` is the local verification entry point.
