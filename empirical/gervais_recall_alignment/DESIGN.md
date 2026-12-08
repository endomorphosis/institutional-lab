# Pre-output design: alignment of mayor and council recall support

Base 579e013500c62d869b701bdb3c9e7d7bded5ca41. Use only its pinned
official Gervais margins (446 returned ballots; four published
Yes, No, and undervote margins). Fix the mayor as index zero and
retain the three council contests. Define K as at least two council
Yes answers on a hypothetical ballot, not a joint decision rule.

Primary estimand: risk difference P(K | mayor Yes) minus P(K |
mayor non-Yes). Sensitivity: compare with explicit mayor No,
omitting mayor undervotes from the comparison but preserving them
in all feasible full ballot tables. Show sharpness with ternary
endpoint witnesses and exact rational rates. Report component
counts/ranges, not additive or independent samples. Use the same
source frame and no assumptions about joint voter behavior.

For mayor-Yes group size m, at most m+2X council Yes marks are
possible there if X supports at least two; the complementary
group contributes at most 3 per ballot. Use this lower bound on
X and at most 1 for any group rate, then certify attainability
of both contrast endpoints. If the proposed bounds cannot be
attained, do not report them as sharp. Independently validate
the raw margins and certificates. Lean covers the counting
inequality and contrast logic, not the data. No ballot linkage,
coordination, individual motives, legal conclusion, or engine changes.
