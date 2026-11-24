# Work portability does not measure residential exit

An institution can let people work across a border without changing where
they live. Conversely, crossing a residential boundary does not reveal
whether someone retained their occupation. These are separate outcomes for
a competition-and-exit model. The enhanced Nurse Licensure Compact (NLC 2.0)
is a useful case where the two should not be combined into a single migration
friction.

## What the study measures

[Tiunn et al. (2026)](https://pmc.ncbi.nlm.nih.gov/articles/PMC13655451/)
compare 12 first-time adopters with 14 comparison states, omitting legacy
members. The ACS residential-inflow panel spans 2010–23. Its numerator
is the weighted count of RNs employed in a destination state who lived in
another state one year earlier; its denominator is the weighted RN workforce
in that destination. The mismatch panel spans 2015–23. It subtracts
the ratio of BLS OEWS payroll nursing employment (including specified
advanced practice roles) to active RN licenses from one. Payroll and license
records are not linked individuals. Working across the border temporarily or
remotely without moving is not a residential inflow.

From Table 2 and its accompanying results (estimates and state-clustered
SEs in percentage points; N counts state-years):

| Outcome | Baseline TWFE: estimate (SE), N, P | Controlled TWFE: estimate (SE), N, P |
| --- | --- | --- |
| Interstate RN inflow share | +0.18 (0.56), 364, .76 | +0.27 (0.61), 310, .67 |
| License–employment mismatch | −5.32 (2.04), 234, .015 | −3.30 (1.63), 206, .054 |

The residential result is imprecise, not zero by construction. The controlled
mismatch result does not meet a 5% significance threshold. Baseline and
controlled columns also change observation sets, so their difference is not
isolated to covariate adjustment. The paper reports a larger negative
mismatch estimate under a staggered design; neither the designs nor their
two outcomes are interchangeable. Adoption is not randomized. The study
cannot identify origin-level outflow, gross residential churn, unique
workers returning to practice, or the effect of exit on a ruler's receipts.

## Ratio nonidentification and what linked counts would add

The appendix executable exposes the two observed ratios with independent
denominators, preserving missing denominators and not clipping the
mismatch into a person-level probability. In a synthetic example, measure
3.08% residential inflow in each frame, separately holding both ACS
aggregates fixed. The two post-period arms have the same 3.30-point
mismatch drop:

| Frame | Active license records | OEWS-style payroll count | Mismatch |
| --- | ---: | ---: | ---: |
| Opening | 53,000 | 29,150 | 45.0% |
| Higher payroll count only | 53,000 | 30,899 | 41.7% |
| Fewer license records only | 50,000 | 29,150 | 41.7% |

The stock levels merely illustrate arithmetic at the study's scale. The
record-count arm does not assert a mechanism or policy effect: it shows
that the ratio alone can improve without any employment gain. Separate
published stock series could tell these two arms apart.

Even with *unique-person* employment totals in a fixed cohort of
size P, opening active count A and closing active count B, gross
activation between snapshots is only bounded by
`max(0, B-A) <= activated <= min(P-A, B)`. Each activation starts outside
the opening employed group and ends in the closing employed group; net
change equals activation minus separation. Assigning the four transition
cells for any integer in this interval yields a feasible table. For a
synthetic fixed group of 100,000, employment rising from 55,000 to 58,300
is consistent with either 3,300 or 45,000 activations, offset by 0 or
41,700 separations respectively. These are endpoint switches, not all
jobs begun or left within the window. The actual paper's counts lack the
fixed-cohort and unique-person guarantees, so these are not empirical
bounds on the sample.

## Implications for model validation

Score destination residential inflow separately from ability to practice
across borders, and separate the administrative license-to-payroll ratio
from local worker transitions. To calibrate directional exit, align
origin/destination, residence and workplace dates, occupational status,
and unique-person identifiers where authorized. To calibrate cross-border
practice without relocation, seek a separate measure of actual cross-border
jobs, shifts or commuting, not license entitlement counts. No association
here is ported into the engine, converted into a universal mobility
multiplier, or treated as evidence for or against a political regime.

```sh
python -m empirical.licensure_portability.nurse_compact
python -m unittest discover -s empirical/tests -p test_nurse_compact.py
```

The executable transcribes published estimates rather than refitting the
study. Tests independently enumerate every pair of employment histories
for up to five distinct workers, validate both sharp endpoint witnesses,
check ratio equivalence, and check separate denominator guards. This is an
empirical observation contract and Python-checked synthetic identification
exercise, not a new Lean theorem.
