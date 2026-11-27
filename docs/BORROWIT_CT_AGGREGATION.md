# Grouping libraries before applying the bonus floor changes the allocation

The [FY2026 award audit](BORROWIT_CT_AWARD_AUDIT.md) applies the
positive-net bonus floor to each published library row. A jurisdiction
model can instead collapse providers into geographic units before
applying that formula. This is a sensitivity to the accounting unit,
not to service volume. Keep every reported lending and borrowing count
fixed and group the library rows by the exact displayed prefix before
the first ` - `. The 190 rows yield 165 labels, including 18 that
cover multiple rows. These labels are not verified jurisdiction IDs.

## The floor and the group do not commute

For each label, compare adding the row-level positive net weights with
adding signed net first and taking the positive part afterward. The
second leaves at most as much weight. Its reduction is exactly the
smaller of the positive and absolute negative piles within the label.
For instance, signed nets +7 and −4 give weight 7 when floored
separately and weight 3 when grouped first.

Let a label's original weight be x and its reduction l; let W be the
original total and L the statewide reduction. With a positive fixed
pool and positive denominators, the bonus change has the sign of
xL−lW. A label that retains positive weight and loses none can gain
when other labels' weights shrink. The gains and losses sum exactly to
zero before rounding. The gross pool has no such floor: grouping
sums its weights and leaves each label's combined base amount intact.

Lean checks the inequality for a list of signed weights, the local
cancellation identity, the cleared numerator, the gain of unaffected
positive-weight labels, and the fixed-pool accounting identities. It
does not establish that any label is a legal grant recipient.

## FY2026 result

Both the raw gross ledger and the documented Waterbury sensitivity
reduce the bonus denominator from **1,074,965 to 1,073,116**, without
changing any combined base allocation within either ledger. Seven
labels lose weight and bonus dollars, 59 gain dollars, and 99 are
unchanged. Gross lending and borrowing totals are held separately;
neither grouping nor the sensitivity repairs their mismatch.

| Displayed label | Bonus weight removed | Change in unrounded bonus, displayed to cents |
| --- | ---: | ---: |
| Derby | 513 | −$162.78 |
| Glastonbury | 474 | −$153.67 |
| Darien | 0 | +$56.17 |

Across the $351,819 bonus pool the positive changes sum to $545.16
when shown to cents (about 0.155% of the pool); losses offset them.
This redistribution is small in this dataset but it arises even
with fixed loans and a fixed budget. It matters to model design:
carry the grant recipient as a separate key from the geographical
unit used for analysis, and apply the rules before aggregating when
that is how the program pays.

## Evidence and limitations

The input is the [published expected award schedule](https://libguides.ctstatelibrary.org/ld.php?content_id=72702154),
not bank payments. Connecticut's [statute, §11-24a(c)](https://www.cga.ct.gov/current/pub/chap_190.htm#sec_11-24a)
describes conditions under which a nonprincipal library may qualify
separately. It is not evidence that our label grouping reflects actual
legal or budget boundaries. The counterfactual does not imply a
merger, new eligibility, observed behavior, measured welfare, or
an effect of jurisdictional consolidation in a political system.

[Exact report](../empirical/borrowit_ct/aggregation_report.json):
`python -m empirical.borrowit_ct.aggregation`. An independent SQL
grouping and exact integer numerators check every displayed label
under both input assumptions.
