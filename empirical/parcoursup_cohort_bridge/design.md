# Run454 locked design: offer and final-acceptance cohort closure

Use the exact Run452 Ministry CSV/dictionary/calendar (Parcoursup 2025).
Test whether offer and acceptance columns support an unchanged-cohort
take-up denominator within each formation. This is separate from the
Run453 origin-time question, which only used final accepters.

Prespecify two classifications, in order:
- reported aid / other terminal-year or new-qualification / other candidates.
  Offers use the three terminale aid counts, their three terminale totals,
  and other offers. Accepters use reported aid among new baccalaureate
  holders, other new holders, and other final accepters.
- general / technological / vocational / other, using the three terminale
  offer counts and their acceptance-side new baccalaureate categories.
Do not assume people stay in those labels, equate aid with income, or
assert equivalence of terminale membership and newly qualified holders.

Check 2025 session, unique keys, nonnegative integer cells, matching
exhaustive row partitions, nested aid counts, and acceptances no greater
than offer-recipient total. Missing or inconsistent rows fail the replay
rather than invent a leftover category or silently treating it as zero.
For each grouping retain totals and, by label and formation, the positive
part of acceptances minus same-label offer recipients. Report rows and
cells with positive deficits (split zero and nonzero denominator); exact
pooled positive parts for comparison; sharp minimum mismatches under the
conditional assumption that every acceptance can be assigned a distinct
offer within that formation. Attain the bound by filling each diagonal
up to its smaller margin, then assigning all residual acceptances from
unused offer capacity in other labels. Report the aggregate matrix of
these synthetic witnesses plus unused offer counts. For a worked example,
report the first formation by lexicographic ID among maxima of the
minimum mismatch, or omit if no discrepancy. A matrix is not a linked
estimate or a feasible behavioral sequence under restrictions not modeled.

The two groupings are separate, potentially overlapping tests, not
additive events. Positive deficits falsify simply using the offer bucket as
the containing denominator for that acceptance bucket. They do not say
whether the source is real cohort/coding changes, measurement differences
or linkage error. Zero deficits show capacity compatibility, not
verified matching. Independent replay of raw margins, feasible witnesses
and minimum needed. Lean proves conditional counting identities only.
No new worlds, calibration defaults, causal uptake, or regime conclusions.
