# All-panel public replicate joining and denominator QA

## Prospective target and why inference was withheld

Before inspecting weighted outcomes, this increment specified a new domain:
all-panel December 2022 domestic/in-frame adults, conditional on twelve domestic,
in-frame monthly records and eleven valid edited February–December mover flags.
The binary outcome is at least two flagged months. Age is measured in December,
not January. Missing/ineligible histories are excluded rather than nonmovers.
This complete-record target is distinct from unconditional adult mobility.

The official [2023 SIPP guide, pp. 157 and 160–163](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2023_SIPP_Users_Guide_AUG26.pdf)
specifies December person weights for calendar-year analysis and 240 Fay BRR
replicates with perturbation 0.5. The [replicate dictionary](https://www2.census.gov/programs-surveys/sipp/data/datasets/2023/rw2023_dictionary.txt)
describes REPWGT0 as equivalent to primary WPFINWGT and lists person/month keys
and REPWGT1–REPWGT240. Its documented weight precision is six decimal places.

The initial implementation required exact base-weight equality and a complete
December join before calculating any ratio or standard error. Real data failed
those checks. Rather than silently choosing tolerances or inventing absent
replicate weights, this release retains a **join/denominator audit only**. It
emits `ratio`, `variance` and `standard_error` as null. Even a synthetic perfect
join does not make this module an estimator.

## What the real files revealed

The primary data contain 39,513 December people across all four panels; the
replicate file supplies 39,484 December people. Base weights are exactly equal
for 13,545 matched people and differ for 25,939, by at most 0.0000005. All
nonzero discrepancies are within half a unit at six decimal places. This is
consistent with representation precision, not proof of a particular rounding
algorithm. A separate exact comparison found that neither round-half-even nor
round-half-up applied to the already rendered primary decimals reproduced all
replicate base weights. Do not silently claim either conversion is exact.

All 29 unmatched primary December people have zero primary weight; one meets
the proposed complete-history domain. The 39,484 matched people include 32,006
complete-domain records (281 repeat flags), 91 December adults with incomplete
histories, and 7,387 outside the December adult domain. Another 750 primary
people have no December row. The report retains these distinct exclusions. It also retains matched person counts
by panel, exact matched domain numerator/denominator sums for all 241 weight
columns, and domain-exclusion totals. No unmatched primary person receives a
fabricated weight. No unmatched replicate December person is accepted.

## Verified mechanics

Both archives, schemas and dictionaries are hash-pinned. Sources stay outside
git. The primary archive is the existing pinned release; new replicate inputs
are identified in `replicate_manifest.json`. The replicate CSV header is exactly
lowercase schema names, so that specific case conversion is checked explicitly.
Every row width is checked. Duplicate primary person-months, duplicate December
replicate people, unexpected person keys, or inconsistent panel/wave joins fail.
Only December weights are summed; monthly observations collapse to persons.
All used weights are finite/nonnegative. Exact integer sums use units of 10^-8;
higher precision is rejected rather than rounded.

The audit domain requires December age >=18, frame 1, household status 1–4 and
domestic state. Complete histories require these residence/frame/status conditions
in every month and valid mover/allocation flags in February–December. January's
flag is ignored. All edited allocation classes are retained except missing/NIU.
The all-panel source scope differs from the reused primary manifest's historical
`wave: 1` analysis label. Earlier reports and their wave-one targets are unchanged.

## Actionable next step

Resolve the precision convention and missing-row policy explicitly against the
release documentation or primary-source clarification. If a bounded numerical
tolerance is justified, disclose it and check its consequence for the point ratio
and all replicate perturbations, rather than silently replacing WPFINWGT. If
zero base-weight records lack replicate rows, document that fact and establish
the appropriate exclusion rule without assuming their missing replicate weights
are zero. Then validate the same-domain 240-replicate ratio calculation against
an independent survey implementation before reporting sampling precision.

A successful join alone does not establish unbiased unconditional mobility,
missing-at-random selection, error-free edits, causal effects or feasible
institutional exit. This audit is not a new holdout or simulator calibration.
It has no national mobility estimate or confidence interval.

## Reproduction

Run `python3 -m empirical.sipp_mobility.replicate_join PRIMARY_DIR REPLICATE_DIR`.
The tracked aggregate receipt is `validation/sipp_replicate_join/report.json`.
Raw public-use data and identifiers are neither tracked nor emitted. Tests use
synthetic records and cover exact sums, precision differences, missing joins,
duplicates, invalid weights and incomplete-domain exclusion. Full real-file
reconstruction is separate from ordinary CI.
