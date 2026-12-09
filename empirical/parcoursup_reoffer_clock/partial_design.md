# Run 501: frozen observation contract and comparisons

Parent `5b5fffd1a537a6527015dd74457debf3963ed81b`. Extend Run 500
without changing the original closed-batch diagnostic. No raw records,
applicant IDs, fitted parameters, policy changes, contact or access requests.

Treat every labeled release as part of a fixed denominator. For one
comparable queue, allow each release at most one first linked offer
through the observation cutoff, and each offer at most one release.
Unmatched offers are outside this cohort's links, not necessarily
overbooking; unmatched releases may be linked after the cutoff.
The data contract must certify the release census and all dispatch
candidates for first links through the cutoff. The cutoff must include
the inclusive deadline for every release. No inferred coverage,
denominator trimming, or treatment of right-censored releases as failures.
Only integer tick chronology, independently verified fixed links and
outside offers, and independently certified bounds on the **number of
links through the cutoff** may constrain the exact support. With no
count restriction, allow zero links. Do not equate matching with causation.

Predeclared witnesses: retain the two releases at 0/1 and compare offer
lists 2/3 and 1/2, deadline 2 and cutoff 3, under open and fully linked
assumptions. For 2/3 additionally check a one-link minimum, fixed early
link alone, fixed early link plus the other offer known outside, and
cutoff 2 (only offer 2 included). Show the range of the earlier-minus-later
share assuming two independent disjoint toy cohorts, not matched outcomes
within one latent queue. Keep all feasible extrema and their witnesses.
Use exact enumeration for up to eight events per side and independently
check support, multiplicities and recovery of the closed subcase on
all small fixtures. Lean isolates the count inequality, tighter count
constraints and fixed example, not census validity or Python refinement.

Primary evidence scope: the eighth ethics and science committee report,
pp. 17–18, documents block calling and overbooking in its 2025
discussion. It motivates allowing offers outside the cohort links, not
asserting those links, parameters, or a current dispatch rule.
