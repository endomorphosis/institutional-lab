# Locked design: prior-authorization interruption and appeal disposition

Use the CMS MCPAR performance-year 2024 public-use CSV and official
data dictionary. Source release groups differing plan contract dates.
Unit is exact state/program/reporting start/reporting end/plan; use
the five stable Question IDs for all resolved appeals, denied, partial
favor, full favor and resolved appeals about reduction, suspension or
termination of previously authorized service. No linkage to filings,
hearings, care, membership, patient identity or legal entitlement.
Frozen CSV SHA256 74834826d8ecd7247160e98b039f64f3ef197544011fabc374efd593ffce0b7c.
Frozen dictionary SHA256 22c388d36c812dd42eef9c965a5d6edd7b3d48a9835e42b3beab6ef4d3431262.

Keep numeric zero, N/A, NR and missing distinct. Canonical decimal or
standard comma grouping only; reject duplicate question rows or extra
measure numbers with these non-repeated IDs. Freeze an exact projection,
retain all rows and tabulate eligibility reasons hierarchically: missing
or nonnumeric total, topic, or any disposition count; numeric topic
greater than total; or three reported dispositions not summing to total.
Apply that exact rule before interpreting a common universe. Include
zero-total rows in coverage, exclude undefined group shares. Report
outcome-partition differences among otherwise numeric, topic-valid
records (positive/negative counts, signed and absolute discrepancies).
Do not normalize unreliable margins or generalize from eligible plans
to all plans.

On eligible rows compute sharp within-plan integer overlap of the
interrupted-service topic and (a) full favor, (b) full or partial favor,
using observed issue/disposition margins conditional on their matching
scope. Show pooled bounds as a weaker benchmark. Include complementary
adverse margins and compare widths and denominator support. No claim
that named remedy was furnished. Verify via independent raw extraction,
direct transport endpoint witnesses and exhaustive small tables. Lean
certifies generic margin arithmetic; no new model defaults or world
runs. These are observational aggregates and conditional identified
sets, not causal estimates of market discipline or governance quality.
