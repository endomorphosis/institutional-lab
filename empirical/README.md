# Independent empirical evidence boundary

This optional, standard-library-only component accepts **independently observed** data and reports unadjusted descriptive summaries. The generic analyzer does not fetch or package external data. No causal effect, institutional superiority or political refutation is established. Unit tests generate temporary, explicitly synthetic fixtures, never historical evidence.

## Run

From the project root:

```
python empirical/analyze.py observed.csv provenance.json
python -m unittest discover -s empirical/tests -v
```

CSV columns must be exactly this order:

```
country,year,institution,executive_constraints,gdp_per_capita,life_expectancy,leader_transition
```

- `country`: consistent, nonempty country identifier. The importer does not equate names or reconstruct country boundaries.
- `year`: integer 1–9999. Exactly one observation per country-year.
- `institution`: documented, nonempty classification. User-defined labels are retained, not ranked.
- `executive_constraints`: normalized to [0,1], with an explicit documented mapping from the original measure; no assumption that different datasets' scales are interchangeable.
- `gdp_per_capita`: nonnegative, comparable monetary units documented in mapping (e.g. constant-price PPP year).
- `life_expectancy`: nonnegative years, with measurement population documented.
- `leader_transition`: 0 or 1, indicating whether the **documented definition** of transition occurred that year, not a claim that all transitions are comparable.

Blank numeric cells are missing, retained and counted, never converted to zero. Blank identifying columns, duplicate rows, malformed column counts, nonfinite numbers and invalid ranges are rejected. The coverage diagnostic identifies unobserved interior years between each country’s first and last retained rows. It cannot determine whether those years should exist in the sample, or detect wholly omitted countries; establish expected sample coverage separately.

A provenance JSON must contain:

```
{
  "source_url": "https://your-authoritative-source.example/dataset",
  "dataset_version": "actual downloaded release identifier",
  "data_kind": "observed",
  "sha256": "SHA-256 of the exact CSV bytes",
  "variable_mapping": {
    "country": "original variable and country-boundary convention",
    "year": "original variable and observation-period convention",
    "institution": "original variables and documented classification rule",
    "executive_constraints": "original variable, scale and normalization",
    "gdp_per_capita": "original variable, unit and price base",
    "life_expectancy": "original variable and population coverage",
    "leader_transition": "original variable(s), aggregation rule and event definition"
  }
}
```

The URL is recorded, not fetched. The importer reads the CSV once and parses those same verified bytes; replacing the path during ingestion cannot substitute unhashed content. This is a CSV snapshot, not an atomic snapshot of the CSV and its separate manifest. A matching hash provides byte integrity, **not** authentication or evidence that a label marked `observed` is true. Review the source and mapping. For merged datasets, retain all component sources, versions and merge code in a supplemental provenance record; do not overwrite them with a misleading single-source claim.

## Output and limitations

Means use the standard-library arithmetic mean implementation to avoid overflowing intermediate sums of valid finite values. This is still an unweighted arithmetic mean, not a change in estimand; last-bit rounding may differ from naive summation.

JSON reports source/version/hash, data kind, country-year counts, distinct-country counts, nonmissing sample sizes, missingness and unweighted arithmetic means by alphabetically sorted institution label. Groups may have different country composition and durations. These summaries intentionally have no significance tests, causal language or winner selection.

Before substantive empirical estimation:

1. Define the precise claim, target population, exposure, outcome, timing and estimand independently of desired conclusions.
2. Inspect original codebooks and licensing. Separate executive constraints from ceremonial monarchy, and ruler survival from resident welfare.
3. Publish the classification mapping and audit hand-coded exclusions. Preserve failed states, annexations, transitions and departing residents where the estimand requires them; quantify survivor selection.
4. Reconcile country identifiers and boundaries, currency/price bases, coverage, missingness and temporal overlap. Document imputation separately; this loader does none.
5. Address confounding, reverse causation, measurement error, staggered treatment and spillovers with an appropriate identified design. Descriptive group means do not do this.
6. Pre-register robustness and sensitivity analyses, inspect heterogeneous effects and uncertain measurements, and use independent holdouts where appropriate.
7. Keep empirical estimates separate from simulator diagnostics and Lean proofs. Proofs certify their formal statements, not observational identification or prose interpretation.

For a separate source-pinned historical benchmark, see the [Archigos 4.1 effective-leader spell clocks](../docs/ARCHIGOS_SPELL_CLOCKS.md). Regenerating that report uses pandas; the generic analyzer remains standard-library-only.

For an agency-to-intermediary ledger and downstream payment sensitivity, see the [EPA IRA bank-custody benchmark](../docs/GAO_BANK_CUSTODY.md).

For active choice versus automatic renewal, see the [CMS Marketplace default-choice benchmark](../docs/CMS_DEFAULT_CHOICE.md). The [Medicare Part D reassignment benchmark](../docs/PARTD_REASSIGNMENT.md) independently audits a change in the default rule and synthetic owner-routing bounds. The [rail transfer audit](../docs/RAIL_TRANSFER.md) checks four ownership dates against actual reporting windows and the cancellation metric. The [Wisconsin open-enrollment aid audit](../docs/WI_OPEN_ENROLLMENT.md) matches district headcounts to reconciled funding without treating either as bank receipts.

## Added observed demographic check (v0.11)

`v11/README.md` describes retained official CDC/NCHS aggregate fertility and
period-life-table sources, deterministic extraction and a retrospective temporal
age-profile benchmark. It fits no simulator parameters and does not establish a
causal government effect or an ESS. Run `python empirical/v11/benchmark.py` from
the project root. Its 13 tests run with the existing empirical test discovery.

## Observed-support diagnostic

The report's additive `coverage` field lists each country's first/last observed
year, observed-year count, and compact inclusive ranges of interior unobserved
years. Its sorted `by_observed_year` list retains the countries represented under
each institution label, exposing changes in sample composition behind the means.
A row with every numeric field missing still counts as an observed row, not a gap.

These are **support diagnostics, not missing-data estimates**. No expected roster
or calendar is invented: country creation/dissolution, boundary changes, source
scope and intentional sampling can explain gaps. No pre-entry or post-exit years
are flagged; wholly omitted countries and absent years outside a country's observed
span remain invisible. Countries observed once have no diagnosable interior gaps.
Institution labels are not harmonized and changes in membership do not establish
regime transitions. No rows are added, imputed, dropped or reweighted; existing
group means are unchanged. Only synthetic fixtures test this feature. It adds no
historical evidence, simulator calibration, causal identification or Lean result.

## Separate PUMS sampling-uncertainty pilot

[DC 2024 mobility pilot](../docs/PUMS_MOBILITY_DC_PILOT.md) verifies three
published PUMS statistics before computing a replicate-weight ratio standard
error. This is a separate estimator and coarse mobility definition, not an
uncertainty correction for the B07001 state-age model.

[Swedish wealth-tax outflow target](policy_exit/WEALTH_TAX_TARGET.md) pins a
registered cross-border migration response to the 2007 repeal. Its typed
comparison separates the annual flow slope from stock changes, universal
exit probabilities, and owner incentives.

- [Historical succession/deposition target](succession/DEPOSITION_TARGET.md):
  descriptive 42-state reign data, exact rounding bounds, and a formal
  demonstration that the aggregate shares do not identify fixed-horizon risk.

[Provisional ballot adjudication](../docs/EAVS_PROVISIONAL_BALLOTS.md) uses official EAC margins to bound the counted share for reported reasons, retaining local reporting and outcome-definition limits.

[Issued unemployment payment timing](../docs/UI_ISSUED_PAYMENT_LAPSE.md)
retains official state UI delay histograms and sharp post-deadline shares
conditional on issuance, not on applying or becoming unemployed.

[Quarter-end reserves](../docs/QTAX_QUARTER_END_RESERVES.md) replay official
state tax collections under stipulated quarterly obligations. The resulting
cash requirements are model outputs, not observed state balances.

[California funded cash](../docs/CA_FUNDED_CASH.md) reconciles reported
month-end General Fund cash, cash flows and temporary debt. Its fixed-flow
loan omission is a separate model replay, not a default estimate.

[Federal civil docket stock and flow](../docs/CIVIL_DOCKET_STOCK_FLOW.md)
compares time to disposition among completed civil cases with the separate
aged share of the still-pending docket. The [case-weighted burden replay](../docs/CIVIL_DOCKET_BURDEN.md) bounds the pending denominator and separates
pooled aged share from the aged count and equally weighted district share. The
[case-mix replay](../docs/CIVIL_DOCKET_CASE_MIX.md) uses two separate September
snapshots to measure the sensitivity of aged counts to one case category.


The [ETA 8401 payment ledger benchmark](../docs/UI_PAYMENT_LEDGER.md)
reconciles the Oregon and Washington monthly reported balances and check
flows, without equating them with daily liquidity or household receipt.

The [Title XII advance benchmark](../docs/UI_TITLE_XII_ENDPOINT.md) keeps
gross advances, same-date peak liability and the January 1 stock separate.

The [ETA 539 benchmark](../docs/UI_CLAIM_WEEK_COUPLING.md) freezes matched
weekly initial claim arrivals and distinguishes calendar-aligned and
independent excess under the same illustrative processing limit.

The [BTS common-ownership replay](../docs/AIRLINE_OWNERSHIP.md) keeps
the same flights, passengers and seats while measuring how separate
operating labels can understate concentration under common ownership.

The [DOJ FOIA closure benchmark](../docs/FOIA_CLOSURE_GRANTS.md) compares
closure time with the disposition of the same request, without treating
a grant decision as proof of delivery or a calendar cutoff as a legal clock.

The [DOJ FOIA appeal bridge](../docs/FOIA_APPEAL_BRIDGE.md) separates
carry-in from new appeals, follows exact pending keys across years,
and keeps reversal/remand distinct from an implemented remedy.

The [Fannie Mae warranty status benchmark](../docs/FANNIE_WARRANTY_STATUS.md)
replays printed post-sale remedy totals and distinguishes reported
status and listed principal from demand cohorts and collected cash.

The [PayPal CEO handover audit](../docs/PAYPAL_CEO_EXIT_DISCLOSURE.md)
separates office and employment dates, a conditional separation-package
valuation, and the issuer's expense adjustment.

The [Oregon small-claims clock fixture](../docs/OREGON_SMALL_CLAIMS_CLOCK.md)
separates the filing event that selects a statutory version from the
qualifying service event that starts the response period. The source
rules are documented; the deadline comparisons are synthetic.

The [2003 California recall overlap diagnostic](../docs/CALIFORNIA_2003_RECALL_OVERLAP.md)
compares statewide and county-level bounds on support for both removal
and the recorded successor, without reconstructing individual ballots.
