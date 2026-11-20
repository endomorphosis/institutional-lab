# Chronological pairs of edited move months

The count benchmark does not distinguish two people moving in adjacent months
from two people moving in separated months when their counts and monthly
marginals agree. This report adds every chronological pair to the **same frozen
selected SIPP domain**, without changing source files, weights or outcomes.
It is a descriptive, in-sample restriction check, not a test with a p-value.

## Observable and denominator

As in `COUNT_BENCHMARK.md`, each matched December complete-record adult receives
one exact December WPFINWGT. The reference year is 2022 in the 2023 release,
using all four panels. The eleven binary signals are February–December edited
TMOVER flags: 2–7 means flagged and 1 means not flagged. The complete-history,
domestic, in-frame, status and December-age criteria are unchanged. January is
excluded. Missing and out-of-universe histories do not become zero-move cases;
all retained edit/allocation classes remain included. These are flagged months,
not a census of actual moves or institutional exits.

For each calendar pair i<j, retain q_i, q_j and weighted E[Y_i Y_j]. Its
independent comparator is q_i*q_j, so a high-activity summer pair is not assigned
the same baseline as a low-activity winter pair. There are 55 calendar pairs.
All have the same person denominator because the domain is complete. For lag
l, there are 11−l calendar pairs; the reported mean joint rate divides the sum
of their weighted joint masses by (11−l) times the domain weight. The independent
mean uses the identical set of calendar pairs. Their ratio is the lag multiplier.

The report retains each pair's raw jointly flagged person count, weighted joint
mass, raw person-pair opportunities and weighted denominator. Raw lag support
counts **pair occurrences**, not unique people: a person can contribute several
pairs at one or several lags. Zero-weight records still contribute to raw counts.
Adjacent and nonadjacent summaries average over 10 and 45 calendar pairs,
respectively; comparing raw total counts alone would confound this difference.

The exact identity sum_(i<j) E[Y_i Y_j] = E[K(K−1)]/2 must hold. The count masses
and all eleven monthly masses must also match the hash-pinned prior report
exactly. These checks prevent a hidden denominator or flag-definition change
from appearing as a new chronological finding.

## Restricted stable-propensity construction

Let M = sum_(i<j) E[Y_i Y_j] / sum_(i<j) q_i*q_j. If M≥1 and M*max(q_i)≤1,
there is a concrete feasible two-point construction: draw one person-level
Z, equal to M with probability 1/M and zero otherwise, then draw monthly flags
independently conditional on Z with probabilities Z*q_i. It matches all monthly
marginals and the **total** pair mass by construction. It predicts every pair
rate M*q_i*q_j, hence the same multiplier M for all lags. Dividing each observed
lag multiplier by M gives a normalized shape comparison; one is the benchmark.

If the feasibility inequalities fail, the code does not claim such a mixture
exists. Zero independent mass leaves M undefined. This construction is only
one sufficient, highly restricted model, not an estimated distribution of
actual mobility propensities. It does not fit the full count histogram or lag
shape. Shared person heterogeneity is an observational alternative to dynamic
state dependence, not something this construction identifies. Its fitted total
pair mass cannot be counted as an independent validation success.

## Retained comparison

The retained domain has 32,006 people. Total mean unordered joint pairs are
0.0105574220255, exactly half the prior factorial second moment. The global
multiplier is 2.24660648726. The two-point construction is feasible; its active
probability is 0.445115780477.

| Lag (months) | Calendar pairs | Raw joint pair occurrences | Mean joint rate | Independent mean | Multiplier / global |
|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 69 | 0.00020269 | 0.00009228 | 0.977699 |
| 2 | 9 | 55 | 0.00022481 | 0.00009479 | 1.055680 |
| 3 | 8 | 70 | 0.00031986 | 0.00009426 | 1.510419 |
| 4 | 7 | 44 | 0.00015307 | 0.00009208 | 0.739935 |
| 5 | 6 | 22 | 0.00010653 | 0.00008472 | 0.559709 |
| 6 | 5 | 28 | 0.00014725 | 0.00008116 | 0.807554 |
| 7 | 4 | 19 | 0.00016111 | 0.00006917 | 1.036759 |
| 8 | 3 | 15 | 0.00022027 | 0.00006131 | 1.599279 |
| 9 | 2 | 5 | 0.00007443 | 0.00005271 | 0.628512 |
| 10 | 1 | 1 | 0.00004733 | 0.00004458 | 0.472602 |

Adjacent and nonadjacent seasonal-product multipliers are 2.19650534 and
2.25884904, respectively. The lag pattern is not monotonically declining:
lag 3 and lag 8 are above the fitted constant multiplier, while several other
lags are below. The lag-10 result has just one raw joint pair occurrence. These
point discrepancies do not statistically reject the stable-propensity model;
they identify additional chronological targets it does not exactly reproduce.
All exact fractions and all 55 calendar-pair cells remain in the report.

## Interpretation and reproducibility

Seasonally matched products and normalized lag multipliers remove only the
specified marginal-rate baseline, not causal confounding. Differences can
reflect person heterogeneity, temporal dependence, edits/imputation, selection
or finite-sample variation. Pair supports are sparse, especially for individual
calendar pairs; long lags have fewer opportunities. No replicate-based variance,
confidence interval or independence-rejection p-value is computed. No national
prevalence, feasible-exit, causal or institutional calibration claim is made.
The inspected data are not a new holdout. No tick-to-year conversion is supplied.

Run `python3 -m empirical.sipp_mobility.lag_pairs PRIMARY_DIR REPLICATE_DIR`.
The primary records and replicate joining fields are freshly streamed with the
same pinned archive hashes and unchanged eligibility routine. The prior count
receipt hash and exact count/month-mass parity are checked. Only aggregate
pairs are retained; no respondent identifiers or trajectories are tracked.
Tests include examples with identical weighted count distributions and monthly
marginals but different chronology, a feasible stable-propensity enumeration,
zero/invalid cases, denominator/support checks, and the retained identity.
