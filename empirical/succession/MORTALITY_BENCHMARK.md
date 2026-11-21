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
