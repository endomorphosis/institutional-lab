# Historical population survival versus the fixture's hard age cap

The [48-tick selector comparison](VACANCY_POLICY.md#dependence-on-the-observation-cutoff)
observes office ends caused only by the model's fixed age cap. Before
claiming its turnover pattern generalizes, check the shape of survival
conditional on the same starting age, rather than matching a mean lifespan.

## Source and reconstruction

[Statistics Sweden, *Dödlighets- och livslängdstabeller för 1751–1815*,
printed p. 407](https://www.lifetable.de/File/GetDocument/data/SWE/SWE000017511790AU1.pdf#page=2),
via the [Human Life-Table Database](https://www.lifetable.de/Country/Country?cntr=SWE).
The scan has separate male and female panels, each with 1751–1790 and
1791–1815 period columns. The benchmark transcribes only integer age
landmarks from the printed *Kvarlevande* (number still alive) columns.
The radix is 10,000; those integers are life-table survivors, not
observed counts of individuals or sample sizes. The PDF examined has
SHA-256 `c89ffa42f1466c25f53876a48a525a7eb7766b33a235dc5f7a8c7e24c6cd09e2`.
Neither the PDF nor the HLD machine-readable tables are redistributed here.

For ages `x < y`, conditional survival is `l(y)/l(x)`. Its complement
is the period-table probability of dying between ages `x` and `y`, given
survival to `x`. The denominator changes with the starting age. These
are synthetic period life-table probabilities under the period's mortality
conditions, not actual followed cohorts. No annual interpolation, sex
pooling, or extrapolation past age 90 is needed.

| Period | Published stratum | Survival age 20 → 60 | Death age 20 → 30 | Death age 60 → 70 | Best hard-cap max error |
| --- | --- | ---: | ---: | ---: | ---: |
| 1751–1790 | Male | 48.9% | 10.2% | 42.0% | 48.9 pp |
| 1751–1790 | Female | 55.8% | 8.2% | 37.9% | 44.2 pp |
| 1791–1815 | Male | 48.8% | 9.4% | 44.6% | 48.8 pp |
| 1791–1815 | Female | 55.2% | 7.8% | 40.5% | 44.8 pp |

The last column enumerates all deterministic cutoff locations over ages
30, 40, …, 90, conditional on reaching 20, and chooses the one minimizing
the largest absolute error. The cutoff can differ by stratum. With all
other mortality absent, rescaling a deterministic age cap cannot change
its all-or-none predictions at each fixed age. Even the best cutoff is
off by **at least 44 percentage points** in each of these panels. This is
a check of the cap alone for same-age residents, not a claim about the full
engine when nutrition or other causes of death vary.

Lean proves the pointwise bound in `SuccessionMortality.binary_error_floor`:
with `n` at entry and `s ≤ n` surviving, the binary prediction has absolute
error at least `min(s, n-s)/n` for positive `n`, and one binary prediction
attains that bound. The code proves the numerator inequality and checks
one printed numerical witness. It does not prove how the life table was
estimated or the empirical validity of its source.

Reproduce the [benchmark report](../../validation/succession_life_table/report.json)
with `python3 -m validation.succession_life_table.benchmark`.

## Where this can be used

Use this as an external **population** survival target for a separately
specified age-dependent alternative. It does not identify ruler mortality,
cause of death, a polity-specific parameter, or years per simulation tick.
No mortality implementation has been changed. Before fitting an engine
with separate starvation and political loss, define the calendar-age
mapping and how the all-cause target constrains competing causes. Applying
the full life-table risk on top of every existing source of simulated death
would generally count some risk twice. Treat these two Swedish periods as
a narrow benchmark, not a model of all preindustrial populations.

### An interval-level check against double-counting

Let `q` be the all-cause probability of dying in a published age interval,
and `b` the probability of dying from risks already accounted for, measured
among the same interval's entrants. The validation calculator takes an
explicit **two-stage interval** model: known risks first, extra risk only
among their survivors. If `b < 1`, the extra conditional probability must
be `(q-b)/(1-b)`, so the total is `b + (1-b) × extra = q`. If `b > q`,
there is no nonnegative solution. If `b = q = 1`, no one reaches the
second stage, and its conditional probability is undefined, not zero.

The [exact-arithmetic replay](../../validation/succession_life_table/residual_report.json)
checks 28 historical age interval targets (seven intervals in each of four
stratum-periods). A synthetic baseline of 0% or 5% per interval is compatible
everywhere and reproduces all four age-20-to-90 survival probabilities
exactly when chained. At 10% per interval, three age-20-to-30 targets
are already overshot: both female strata and the later male stratum.
This rejects that hypothetical baseline in those strata; it does not
estimate how many deaths were caused by hunger, disease, or any other
source. The three failed stratum-periods do not receive a reconstructed
long-run curve.

Lean's `SuccessionMortality.remaining_deaths_iff` proves the finite-count
feasibility bound and `remaining_deaths_unique` checks uniqueness of the
extra death **count**. The computed conditional probability is an accounting
choice for these two stages, not an identified cause-specific hazard or
assumption that causes are independent. A full engine would still need
within-interval timing and an age grid, comparable baseline risk sets,
and a check that adding risk does not itself change baseline deaths.
Deposition and departure are office ends, not population deaths.

Reproduce with `python3 -m validation.succession_life_table.residual`.

### Five-year anchors narrow uncertainty without identifying annual timing

The same Statistics Sweden scan also publishes ages 25, 35, …, 85. The
[timing audit](../../validation/succession_life_table/timing_report.json)
adds those values, then brackets survival to intermediate ages without
imposing a constant annual hazard or interpolating death dates. For an
observed entrant age `x` and a later target age `y` bracketed by observed
ages `a ≤ y ≤ b`, the sharp monotone range is
`[l(b)/l(x), l(a)/l(x)]`. Its endpoints correspond to placing the deaths
in that band entirely before or entirely after `y`. Those are limiting
assignments that keep **all** published anchors fixed, not historical
claims about when people died.

| Period | Stratum | Age 60 → 67, ten-year anchors | Age 60 → 67, all five-year anchors |
| --- | --- | ---: | ---: |
| 1751–1790 | Male | 58.0–100% | 58.0–80.1% |
| 1751–1790 | Female | 62.1–100% | 62.1–82.4% |
| 1791–1815 | Male | 55.4–100% | 55.4–77.9% |
| 1791–1815 | Female | 59.5–100% | 59.5–80.7% |

Even after using the published age-65 count, the age-67 survival intervals
are about 20–23 percentage points wide. Lean proves the underlying finite
count statement in `SuccessionMortality.interior_survivors_iff`: each
integer between adjacent counts is feasible and no other one is. Fixing
the positive entrant count turns those counts into survival fractions.
These are shape-only bounds at one point, not uncertainty intervals from
a statistical model. When varying several points jointly, their survival
values must also remain nonincreasing.

The numbers concern ordinary residents under the published period-table
assumptions. They do not estimate a ruler's tenure or map years to simulation
ticks. An annual alternative that is intended to inform the political
mechanism should report sensitivity to plausible within-band timing
instead of treating one interpolant as observed data.

Reproduce with `python3 -m validation.succession_life_table.timing`.

### Can unobserved timing reverse a single appointment comparison?

The [appointment sensitivity assay](../../validation/succession_life_table/appointment_report.json)
takes one hypothetical vacancy. The child-priority choice is 55 years old;
the rotation choice is 60. Both are eligible, belong to the same published
resident stratum, and follow the same calendar-age survival curve. The
outcome is survival to a fixed time after appointment, not any other kind
of office loss. Kinship only selects the age; it does not affect the
mortality schedule.

For two- and seven-year follow-up, the two target ages lie in different
five-year bands. For the lower difference, put the younger nominee's
target-band deaths early and the older nominee's target-band deaths late.
Reverse these assignments for the upper difference. All published
survivor counts, including those at the entrants' ages, are unchanged.
The schedules are deliberately extreme witnesses, not plausible annual
estimates. They attain the bounds because the two target bands do not
overlap; the helper rejects shared-band cases instead of subtracting
marginal bounds that may not be jointly attainable.

| Follow-up | Age targets | Younger minus older survival, 1751–1790 males |
| --- | --- | ---: |
| 2 years | 57 vs. 62 | −14.5 to +19.9 pp |
| 5 years | 60 vs. 65 | +5.4 pp |
| 7 years | 62 vs. 67 | −11.6 to +27.5 pp |
| 10 years | 65 vs. 70 | +10.5 pp |

In **each of the four** Swedish stratum-periods, the observed anchors
identify the younger nominee's advantage at five and ten years. The same
anchors allow either sign at two and seven years. An assumption about
within-band timing can therefore determine the conclusion of a
short-window age-only appointment test. This is neither a reversal
observed among actual officeholders nor a reversal of the full simulated
turnover panel. There is no migration, political loss, further succession,
or mapping to engine ticks. The assay uses the preceding Lean-verified
count bound; it adds no Lean theorem.

Reproduce with `python3 -m validation.succession_life_table.appointment`.

### Add an explicit nondecreasing annual mortality assumption

The preceding reversal allows very abrupt drops followed by flat survival.
If annual death risk is assumed never to fall after age 50, the reversal
cannot occur in this same-age-stratum appointment comparison. Conditional
one-year survival then never rises with age. Every annual factor for the
55-year-old is at least as large as the corresponding factor for the
60-year-old. Multiplying them preserves the ordering for any common
follow-up. Lean checks that product inequality for common-scale integer
probabilities in `SuccessionMortality.younger_survival_ge`.

This extra assumption is feasible in all four tables: assign each
five-year band's survival ratio an equal fifth-root factor in each of its
years. The exact five-year ratios are ordered from age 50 onward. This
constructs one fit, not an estimate of the actual annual hazards.

* **Two years:** the younger nominee weakly leads, but an exact tie is
  compatible with all anchors in each stratum. Hold the first seven
  annual factors from age 55 constant. If `C`, `R` and `N` denote the
  five-year factors combined over ages 55, 60 and 65 respectively, the
  remaining three factors in the age-60 band can all be
  `(R / C^(2/5))^(1/3)`. This fits without rising factors exactly when
  `R^5 ≥ C^2 N^3` given the ordered bands; the test uses exact fractions.
* **Seven years:** the five-year lead is observed in the anchors, and
  the final two factors cannot favor the older nominee. The seven-year
  survival difference is at least `(C-R) × N`, since the older nominee's
  last two years cannot be worse than the full five-year age-65 band.
  The conservative lower bound is about 3.9–4.6 percentage points across
  the four strata; it is not claimed sharp.

The contrast with the earlier sign-reversal witnesses is conditional
on a **new shape assumption**. The historically published five-year
ratios can accommodate it but cannot establish annual monotonicity. These
are resident survival calculations for a hypothetical vacancy, not results
on dynastic stability or a simulation-engine mortality change.

Reproduce the [shape sensitivity report](../../validation/succession_life_table/monotone_report.json)
with `python3 -m validation.succession_life_table.monotone`.
