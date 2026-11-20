# Prospective monthly residence measurement target

This is a tested normalized measurement fixture, **not a microdata importer,
SIPP estimate, calibration, or new holdout**. No public respondent file has been
downloaded. It proposes a falsifiable observable richer than annual endpoints,
without mistaking either for feasible institutional exit.

## Official source basis

The Census [2023 SIPP Users' Guide, Residence section, pp. 59–61](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2023_SIPP_Users_Guide_AUG26.pdf)
describes monthly residence histories. `ERESIDENCEID` is scoped within original
sample unit `SSUID`, not a globally geocoded dwelling. `TMOVER` codes 1 as a
nonmove and 2–7 as types of domestic move. January is unavailable for new
respondents; returning respondents can use previous December information.
The guide explicitly retains some residence-ID changes that disagree with
`TMOVER`, reflecting different definitions of moving. Thus neither field should
silently overwrite the other. The document URL is version-specific, but its
bytes are not pinned here; this is a documentation reference, not a data receipt.

Census [SIPP content documentation](https://www.census.gov/programs-surveys/sipp/about/sipp-content-information.html)
states the history covers up to five residences occupied for at least a month,
including the interview address. Monthly records cannot identify all short,
within-month moves or an unrestricted event count.
The [2023 data release page](https://www.census.gov/programs-surveys/sipp/data/datasets/2023-data.html)
places its reference period in January–December 2022, not 2023.

## Executable proposed contract

`observe(rows, baseline_ages=..., reference_year=2022,
clock_basis='calendar_month')` accepts immutable `Month` records, explicitly
normalized by a future importer. Their fields are original sample ID, person ID,
month 1–12, residence ID or `None`, and normalized mover code 1–7 or `None`.
Blank/NIU/suppressed/unsupported raw values require a documented importer decision;
this code does not guess raw sentinels, person keys or survey eligibility.
The current integrated simulator cannot supply this contract by calling ticks
months. There is no conversion parameter. A dishonest caller can relabel ticks;
this type check is not authentication.

The fixed cohort consists of January records whose declared completed January
age is at least 18. Baseline ages must be known and cover exactly the January
roster, including children. Later entrants are reported separately and excluded.
This is an analyst-defined baseline cohort, not the ACS current-resident age-1+
denominator or a claim about the SIPP official estimation universe.

There are eleven opportunities, February through December. January's mover flag
is always ignored, even if available, to keep one common window across waves.
For each adjacent pair with known IDs, count an ID change. Separately count
months with mover codes 2–7. A missing month breaks both neighboring ID pairs;
never join across the gap. A present flag can remain observed when the preceding
ID is absent. Jointly observed disagreements are counted rather than repaired.
This distinction is essential for a future falsification test: the model would
need both observables, not just an annual different-address indicator.

Output includes observed/missing person-months, observed transition/flag
opportunities, each change count, discordance, and separate complete-history
counts. Each repeat share uses only histories complete for its own measure;
the two denominators can differ. Returns count complete ID histories with at
least two changes and equal January/December IDs. This is a return within the
sample-scoped coding scheme, not a verified same-building geolocation.
No individual identifiers are emitted. Ratios are exact rational numbers, with
null for empty denominators.

## Attrition and uncertainty: deliberately not solved

Missing followup is not assumed nonmoving. Missing months can reflect loss to
followup, death, emigration, eligibility changes or unavailable information;
the fixture cannot distinguish those causes. Complete-history shares are
selected-sample summaries, not unbiased baseline-cohort population estimates.
No independence, standard errors, confidence intervals or sampling precision
are inferred from the counts. An empirical implementation must pin actual data,
validate eligibility/status and allocation variables, choose appropriate weights
and replicate-variance methods, and audit attrition before national estimation.
Unweighted normalized records alone are insufficient. No estimator is exported
by this module and no published ACS/SIPP comparison is performed.

## Falsifiable fixture and next test

The fixed synthetic fixture has three baseline adults, one child and a later
entrant. One adult returns A→B→A, another changes A→B with a nonmove flag, and a
third lacks months 5–12. It yields 25 comparable ID transitions, three changes,
25 observed flag months, two flagged months and one disagreement. Two histories
are complete for each measure, giving a repeat share of 1/2 and one coded return.
Eight missing adult person-months are visible. These numbers test software only.

A prospective empirical test would freeze a compatible model observation rule,
reference window and weighting/attrition plan **before** inspecting a designated
new target, then compare repeat-change/flag composition and discordance using
the same definition. The present module supplies the measurement calculation,
not such a validated model bridge. No evidence here identifies barriers,
institutional choice, ruler incentives, welfare or causal effects of exit.

Run `python3 -m unittest empirical.tests.test_sipp_mobility -v`.

## Pinned release follow-on

The original fixture above remains synthetic. The subsequent
[`INGEST.md`](INGEST.md) documents an actual pinned 2023-release wave-one
normalization and aggregate-only unweighted diagnostic, including dictionary
codes, allocation flags and explicit selection. It does not turn the fixture
into an empirical model validation or feasible-exit estimate.

The follow-on [`WEIGHT_READINESS.md`](WEIGHT_READINESS.md) audits released
December person-weight coverage across panels and computes exact binary-completion
sensitivity for the selected cohort. It deliberately does not attach national
estimates or survey confidence intervals to the wave-one-only calculation.

[`REPLICATE_JOIN.md`](REPLICATE_JOIN.md) reports a real all-panel join and
denominator audit of the released 240 replicate weights. It exposes base-weight
precision differences and unmatched December rows; no ratio or standard error
is reported pending an explicit validated policy for those discrepancies.

## Exact conditional ratio follow-on

[CONDITIONAL_RATIO.md](CONDITIONAL_RATIO.md) computes the matched complete-record
point ratio, primary-versus-replicate-base perturbation envelope, and exact
primary-centered versus replicate-base-centered Fay quadratic sensitivity.
It preserves the earlier QA receipt and distinguishes verified arithmetic from
unestablished population uncertainty; no population SE or CI is reported.

## Monthly count mechanism benchmark

[COUNT_BENCHMARK.md](COUNT_BENCHMARK.md) reports the weighted edited-month count
histogram on the same matched complete adult domain. Exact mean-fitted binomial
and month-specific independent predictions are compared with observed any,
repeat and second factorial moments. This is a descriptive mechanism check,
not an independence p-value or an institutional-exit calibration.

## Chronological pair diagnostic

[LAG_PAIRS.md](LAG_PAIRS.md) retains all 55 calendar-pair joint rates and lag
summaries on the frozen count-benchmark domain. Seasonal-product normalization,
raw support, denominators and an explicitly feasible restricted stable-propensity
construction separate count concentration from chronological shape without
claiming causal identification or statistical significance.

[PROPENSITY_COUNTS.md](PROPENSITY_COUNTS.md) checks the stable two-point
benchmark against the full count distribution, without fitting higher-order
targets, and gives a necessary third-factorial-moment bound for the stated
stable multiplicative class.

[PANEL_TRANSPORT.md](PANEL_TRANSPORT.md) checks whether the frozen 2022 pair
multiplier transports to the next release's incoming Wave 1 panel after
conditioning on its own marginal month rates. Participant-key overlap checks,
selection rules and cross-release limitations are recorded.

[STAGE_TRANSPORT.md](STAGE_TRANSPORT.md) repeats the cross-release comparison
with the source restricted to incoming Wave 1, and decomposes the multiplier
gap arithmetically without attributing it to a causal wave effect.
