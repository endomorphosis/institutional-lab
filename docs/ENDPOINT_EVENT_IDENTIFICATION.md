# Residential endpoints cannot calibrate move-event rates or feasible exit

## Validation question and source choice

Can the integrated simulator's completed person-move counts be checked against the pinned 2024 ACS B07001 residential mobility target? **Not directly.** This increment supplies a falsifiable target-readiness contract and one exact identification calculation rather than an incomparable fit score.

The repository already has national/state prior-year ACS endpoint forecasts, roster observation adapters and missing-endpoint bounds, plus a distinct DC PUMS age profile with replicate-weight sampling analysis. Those assess endpoint composition or its uncertainty, not event histories or institutional feasibility. PUMS is not a substitute estimator for B07001, and the CPS labor-transition exercises concern different states/denominators. This diagnostic uses only the existing hash-verified primary national ACS B07001 table and metadata, freshly re-extracted with the existing strict parser. It downloads nothing and alters no pinned input, forecast, observer or simulator rule.

The table was inspected in earlier work: this is **not** a new held-out historical validation. Source URLs, retrieval information and original hashes remain in `empirical/residential_mobility/manifest.json`; the generated report retains both input hashes. The [source README](../empirical/residential_mobility/README.md) documents the Census definitions and published margins of error. Hash checks establish local byte consistency, not independent authentication.

## Target contract and explicit refusal

The report's machine-readable target contract requires all six declarations:

| Dimension | Target | Integrated event-count candidate |
|---|---|---|
| Outcome | Residence-one-year-ago endpoint counts | Completed person-move events |
| Denominator | Currently living domestic residents age 1+ | Endogenous tick population |
| Clock | Rolling calendar year at interview | Ticks without calendar crosswalk |
| Geography | Stable dwelling, county, state, abroad | Abstract society sites |
| Coverage | Households and group quarters | Modeled founders and entrants |
| Weighting | Current-resident population | Unweighted simulated events |

The compatibility checker reports every missing/mismatched dimension and returns `refuse_conversion_or_scoring` for this candidate. Merely matching declared strings does not establish actual coverage, representative sampling, geography or correct observation code; even a matching contract authorizes only an endpoint-composition check, never an event hazard or feasible-exit interpretation.

A future compatible observation must use actual calendar birth dates and residence endpoints through the existing roster adapter, preserve current-resident inclusion/exclusion rules, supply defensible geography and population weights, and address interview-window/coverage alignment. Renaming a tick “year,” mapping three political regimes to three US states, or dividing migration events by founders does not satisfy these requirements. No simulator goodness-of-fit score is produced here.

## Exact conditional history bounds

Let N be a fixed cohort of current residents represented by the target and D the number whose dwelling differs from their dwelling one year earlier. Define A as people in that **same current-resident cohort** with at least one residential move during their lookback interval, and E as the total move events of those people during those intervals.

Every changed endpoint needs at least one event, hence `A ≥ D` and `E ≥ D`. A same-house endpoint does not rule out an away-and-return path. Without an assumed event cap:

* `D ≤ A ≤ N`.
* `D ≤ E`, with no finite upper bound for a nonempty cohort.

Under a maximum M moves **per person** in the interval:

* M=0 is incompatible with D>0; otherwise A=E=0.
* M=1 forces A=E=D.
* M≥2 gives `D ≤ A ≤ N` and `D ≤ E ≤ M N`.

These are sharp **marginal** extrema under unrestricted residential paths with at least three possible dwellings and no imposed minimum travel time. Lower extrema use no moves for same-house residents and one for changed endpoints. Upper ever-moved counts use two-event return trips for same-house residents. Upper event counts can give each resident exactly M events: two-site returns handle even lengths; three-site cycles handle odd return lengths ≥3; changed endpoints use suitable paths ending elsewhere. The construction need not respect actual geography-specific travel constraints, household coordination, housing capacity, mortality histories or institutional admission. It is an explicit history relaxation, not a physical migration model. The intervals describe extrema, not a claim that every intermediate integer event total is attainable: for N=1 and D=0, one event is impossible even though zero and two are possible. Empty-cohort shares are null, not zero.

No cap is inferred from ACS. The report shows uncapped, M=1 and M=2 scenarios for the national total and every one of the 15 age bins. Counts are published weighted **survey estimates treated as fixed inputs for algebra**, not literal known microdata populations. These are not confidence intervals and do not propagate sampling, nonresponse, imputation or other survey uncertainty. The generic history theorem applies to counts; plugging in estimates does not certify bounds on unknown true population quantities.

## Pinned national calculation

N = 336,636,468; same house = 297,038,514; D = 39,597,954. The exact lower ever-moved share is `6,599,659 / 56,106,078` (about 11.7628%).

| Assumed cap | Ever-moved persons | Move events |
|---|---|---|
| None | 39,597,954 to 336,636,468 | At least 39,597,954; no finite upper bound |
| At most 1 | Exactly 39,597,954 | Exactly 39,597,954 |
| At most 2 | 39,597,954 to 336,636,468 | 39,597,954 to 673,272,936 |

The single-move assumption collapses the interval because it excludes all return trips, not because the table establishes that assumption. The two-move assumption permits every same-house resident to have moved away and returned. These extremes expose nonidentification; they are not plausible empirical forecasts.

## Feasible institutional exit remains unidentified

[The full-history witness](EXIT_HISTORY_WITNESS.md) extends this limit to
identical realized monthly paths with opposite counterfactual owner incentives.

`institutional_feasible_exit_share` is null in every scenario. Residential moves include ordinary within-jurisdiction changes and do not measure opportunity, admission, liquidity, motives or counterfactual escape from a particular institutional policy. People who never move may have many feasible options; an observed residential move does not establish the policy-specific outside option of interest. No lower bound on that institutional-feasibility quantity is asserted from D.

The current-resident cohort excludes deaths and people who left and remain abroad, while including arrivals from abroad; it is not an origin risk set. “From abroad” includes the documented territories/returning-resident conventions, and annual interviews use overlapping lookback windows rather than a single calendar-year event census. Consequently these conditional history bounds must not be applied to integrated-engine event totals or used to infer an origin-population annual exit hazard.

## Reproduce and falsify

`python -m empirical.residential_mobility.event_history_identification` regenerates the compact report from verified raw bytes.

`python -m unittest discover -s empirical/tests -p test_event_history_identification.py -v` independently enumerates all adjacent-distinct paths among three dwellings through four moves and small cohorts, checking exact extrema, impossible caps, empty cohorts, age partitions and compatibility refusals. A successful endpoint adapter does not silently bypass the refusal for event/feasibility conversion. `make check` is the aggregate gate.
