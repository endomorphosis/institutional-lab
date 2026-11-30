# Provisional voting: observed margins, not individual adjudication

A fair comparison of exit and electoral voice should not treat access to a
ballot as equivalent to having the vote counted. Provisional voting gives a
measurable example of that distinction. This benchmark uses U.S. Election
Assistance Commission (EAC) administrative reports. No turnout model, voter
eligibility classification, strategic response, or whole-society mechanism is
fitted or changed.

## Source and observation boundary

Use the official [2022 EAVS v1.1 and 2024 EAVS v2.0 releases](https://www.eac.gov/research-and-data/studies-and-reports).
The parser pins both archive SHA-256 digests and member names. The
[2022 instrument](https://www.eac.gov/sites/default/files/EAVS%202022/2022_EAVS_FINAL_508c.pdf)
and [2024 instrument](https://www.eac.gov/sites/default/files/2024-04/2024_EAVS_FINAL_508c.pdf)
define the following within the reporting jurisdiction:
- E1a: voters who submitted provisional ballots.
- E1b and E1c: provisional ballots counted in full or in part, respectively.
- E2a: ballot given because the voter did not appear on the eligible-voter list.
- E2i, **2024 only**: provisional ballot associated with same-day in-person
  registration. In 2022 the same field code was an “Other” category.

E2 subdivisions refer to the E1a submitted population, but are not linked
ballot by ballot to E1b/E1c. We use the relevant reported reason as a subset
of the stated local total. We do not assume all reason counts were reported
or can be verified to sum to the total, use E3 denial reasons as cast reasons,
or infer individual eligibility. Full-or-partial counts add the two
instrument-defined disjoint categories; the considered frame requires both
to be reported.

The analysis covers local reporting records within the 50 states and DC.
A panel includes records with positive observed E1a, the required nonnegative
numeric margins and each required subset no larger than E1a. “Not applicable”
(-88), “data not available” (-99), and blanks are not zeros. Reporting records
with no known positive submissions or impossible required margins are omitted,
with reason-specific counts and excluded known cast mass retained. A duplicated
2022 local code for Greenville, WI appears twice with different source names
and zero cast both times; it contributes no ballots. Official rows rather
than counties or states are the finest unit. Missingness, local reporting
practice, and changes in composition limit comparisons across panels or years.

## Exact comparison

Given local cast n, reported reason r, and counted for the chosen endpoint c,
the unknown reason-and-counted cell x is in **[max(0, r+c−n), min(r,c)]**.
Each attainable integer x leaves nonnegative cells r−x, c−x and n−r−c+x,
so there is no narrower marginal-only interval. Non-overlapping local
records can attain their endpoints separately; sum these to get sharp
aggregate bounds for the retained frame. Pooling first within states or
across the frame discards constraints on where ballots belong and can only
widen the interval. All levels use identical ballots within a panel. These
are compatible ranges, not confidence intervals.

| Reported reason, full-count endpoint | Retained rows | Ballots with reason | Pooled | State-stratified | Local-stratified |
| --- | ---: | ---: | ---: | ---: | ---: |
| Not on eligible list, 2022 | 1,936 | 187,594 | 15.43–100% | 25.88–90.33% | 34.15–83.90% |
| Not on eligible list, 2024 | 2,105 | 591,632 | 29.34–100% | 37.14–85.17% | 40.67–79.90% |
| Same-day registration, 2024 | 652 | 165,192 | 11.12–100% | 77.86–100% | 79.69–99.27% |

In the full-count available 2024 same-day panel, 73.46% of all provisional
ballots on those same 652 rows were counted in full. The local lower bound
for the same-day subgroup is **79.69%**. Assigning the pooled rate to that
subgroup would not reproduce the local margins. The routing to provisional
voting matters for how an administrative observation model is checked.

This does **not** establish an advantage from same-day registration. The
652 rows contain 553,247 of the 1,713,192 submitted ballots with reported
counts across in-scope source rows, and exclude missing totals entirely.
On the narrower 450-row frame that reports both counting endpoints, the
full-count bounds **do** include the all-ballot rate (54.56–99.61% versus
66.83%). On those same 450 rows, full-or-partial bounds **exclude** the
all-ballot rate again (84.10–99.61% versus 74.78%). Reason cohorts themselves
are retained separately and not treated as a matched causal comparison.
Voters who never submitted a provisional ballot and non-provisional voting
are outside the denominator. The 2022/2024 differences are not trends.

**Lean 4:** `ProvisionalBallotOverlap` proves the equivalence to four
nonnegative cells, endpoint order on valid margins, and the two one-merge
inequalities for pooling. It does not verify the raw reports, their
within-jurisdiction classifications, or a causal political mechanism.

**Empirical role:** These are observed reporting constraints combined with
formal arithmetic, not simulated outcomes. A simulation can later be
benchmarked on these exact endpoint definitions and reporting windows; these
results do not supply a universal voter-level acceptance probability, much
less a democracy versus neomonarchy verdict.

## Reproduce

Download the exact 2022 v1.1 CSV ZIP and 2024 v2.0 CSV ZIP linked above (the
[report](../empirical/eavs_provisional/report.json) contains their direct URLs
and hashes). The repository does not duplicate the full archives. From root:

    python3 -m empirical.eavs_provisional.provisional --archive-2022 2022.zip --archive-2024 2024.zip
    python3 -m unittest discover -s empirical/tests -p test_eavs_provisional.py -v
