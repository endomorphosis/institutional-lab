# Possible pairs do not tell us how much traffic uses them

[Connecticut's unadopted budget cut](BORROWIT_CT_BUDGET_SENSITIVITY.md)
would cross an illustrative grant-only lending threshold of 35¢ for
238 of 35,910 ordered library pairs at the published FY2026 weights.
That is **0.66% of pairs**, not 0.66% of loans. The public counts record
who lent and which home libraries' patrons borrowed in aggregate; they
do not give this analysis a joint route matrix.

## Complete only the published margins

Treat each library's reported lending total as a row capacity and each
home library's reported borrowing as a required column total. The raw
record has 31,235 more borrows than loans. Add one explicitly unclassified
supply row of that size so a matrix can satisfy both totals. The previously
documented Waterbury sensitivity instead leaves 25,902 unclassified.
Neither puts the mass at an actual library, says why the totals differ,
or treats it as traffic on a sensitive route.

No real library can match itself in either version. In the stricter
sensitivity, also rule out matches between real libraries with identical
displayed town prefixes. This is not a legally verified service-area
graph. [Connecticut's §11-31a](https://www.cga.ct.gov/current/pub/chap_190.htm#sec_11-31a)
also accounts for principal-library designations and patron residence.
The unclassified supplier can fill any column in both versions.

## Sharp endpoints under these assumptions

| Lending margins | Minimum on sensitive routes | Maximum on sensitive routes | Maximum share of reported lending |
| --- | ---: | ---: | ---: |
| Raw | 0 | 222,183 | 8.4601% |
| Waterbury sensitivity | 0 | 222,183 | 8.4430% |

Both limits are attained with integer certificates under both edge
policies, not just bounded by a relaxation. The lower certificate avoids
all sensitive pairs. Only Darien and Manchester could lend on those
pairs under the modeled threshold, so the upper count cannot exceed
their combined supply, 108,174 + 114,009. The upper certificate attains
that count and completes all remaining margins. The shares exclude
the artificial supply. We do not assert that every intermediate integer
is attained.

Lean proves that summing marked row flows is bounded by their supply
and checks the two-provider cap. A separate Python verifier reads the
sparse matrices, constructs the full tables, reclassifies the 238 pairs
without the production classifier, and checks every row, column and
edge. The generator's search is not used to validate its certificates.

## Interpretation

The 8.46% upper bound is **traffic on modeled sensitive routes**, not a
predicted drop in loans. The proposal was not adopted and the avoidable
cost is synthetic. The published margins alone do not tell us which of
these hypothetical routes carried traffic, how providers respond to
funding, or what residents' welfare would be. Verified service-area
IDs and partner-level counts would tighten these assumptions.

[Exact report](../empirical/borrowit_ct/route_exposure_report.json) and
[sparse certificates](../empirical/borrowit_ct/route_exposure_certificates.csv).
Run `python -m empirical.borrowit_ct.route_exposure` and add
`--certificate` for the CSV. Its first three columns index the ordered
ledger, policy and endpoint arrays in the report. The fourth and fifth
are zero-based input-row indices. Lender 190 is the unclassified row.
