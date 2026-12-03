# Reported whole-day food shortfall does not identify consecutive days

The [integrated founder audit](REGIME_FOUNDER_DEPRIVATION.md) counts
adjacent zero-intake meal phases in a synthetic model. A real survey gives
a useful measurement check, not a value for that simulator parameter.
[December 2023](https://www.census.gov/data/datasets/2023/demo/cps/cps-food-security.html)
and [December 2024](https://www.census.gov/data/datasets/2024/demo/cps/cps-food-security.html)
CPS Food Security Supplements ask if an adult went a whole day without
eating because of insufficient money for food; a past-30-day follow-up
records how often, not on which days.

## Observation contract

Use one record per interviewed household (HRINTSTA=HRSUPINT=1, reference
person PERRP 40/41), restricted to one-person civilian households
(HRNUMHOU=1 and HRHTYPE 6/7) with the reference person at least 18. This removes
ambiguity over which current adult household member is being described.
Keep housing tenure at the time of interview as a descriptive grouping;
it need not be the tenure when a shortfall happened. Count only
affirmative past-30-day responses to HESSHM1 for the estimand. Retain a
routing cross-tab against HESSH1 for the eligible sample. A screened or
missing response is not coded as no hardship; nonrespondents and screened
households are not estimated by the conditional bounds.

Under the interpretation of HETSSHMF1 as a number of distinct shortfall
days within a 30-day calendar, one day cannot form a pair. Two or more
can be placed together. Fifteen can be placed on alternate days; sixteen
or more force a pair. For a reported range [L,U], a consecutive pair is
certain only if L ≥ 16 and possible if U ≥ 2. A missing follow-up among
affirmative reporters permits 1–30 days. The 15–21 category is not a
guaranteed pair: 15 alternating dates are compatible. These bounds are
sharp conditional on the responses, distinct days, and the absence of
timing constraints between households.

The [2023 technical documentation](https://www2.census.gov/programs-surveys/cps/techdocs/cpsdec23.pdf)
uses exact 1–7 and buckets for 8–14, 15–21 and 22–30; the field-specific
[2024 dictionary](https://www2.census.gov/programs-surveys/cps/techdocs/cpsdec24.pdf)
lists exact 1–5 and code 7 for 6–7, with the same higher buckets. The later
generic categorization table still shows 1–7 as exact; the 2024 field
dictionary is used here. Treating that 7 as exact does not change any
reported bounds, as 6 and 7 imply the same ambiguity about adjacency.

## Empirical bounds among affirmative reporters

HHSUPWGT supplies household weights. Percentages use the weighted
affirmative group in each year, keeping missing follow-up in the
denominator. The first two columns are unweighted sample counts.

| December | Eligible households | Affirmative households | Guaranteed ≥2 distinct days | At least one adjacent pair |
| --- | ---: | ---: | ---: | ---: |
| 2023 | 9,586 | 147 | 85.94% | 8.00–93.61% |
| 2024 | 10,005 | 155 | 79.06% | 9.45–83.19% |

The contrast is substantive: most affirmatives report enough information
to establish repetition, but not adjacency. For cash renters alone,
the adjacent-pair ranges are 5.49–95.18% and 0.64–82.56% respectively.
These are not confidence intervals or evidence of tenure or year effects;
no replicate-weight variance estimates or representative general-population
prevalence is supplied. The no-cash-rent subgroup is included for
accounting but is especially small. Both releases are cross-sections,
not a matched household panel.

**Lean 4:** CalendarAdjacency proves that an adjacent pair requires at
least two positive days and that a 30-day binary calendar with at least
16 positives has an adjacent pair. Regression calendars with equal
15-day totals but different placement demonstrate the nonidentification.
The proof does not authenticate survey responses, routing, or weights.

**Use in the simulator:** Do not fit the adjacent-tick endpoint directly
to the frequency response. A valid comparison needs a measurement layer
mapping simulation days, food resources and respondent scope to the
survey instrument. No simulator run, causal comparison, or parameter fit
was made here. The report contains aggregate counts and weights only.

Reproduce from the dates' DOS/Windows supplement archives:

    python3 -m empirical.cps_fss_adjacency.assay --release-2023 dec23pub.zip --release-2024 dec24pub.zip


The [longest-run extension](CPS_FSS_LONGEST_RUN.md) uses these frozen
weights to bound persistence beyond adjacency without imputing dates.

The [Table S-9 daily benchmark](CPS_FSS_DAILY_BENCHMARK.md) instead
preserves all-household adult prevalence and coarse conditional duration
from the two USDA publications. It does not identify date sequences.

The [adult-roster extension](CPS_FSS_ADULT_ROSTER.md) repeats the
observation bounds for one adult living with children and explains why
multiple adult calendars need different assumptions.
