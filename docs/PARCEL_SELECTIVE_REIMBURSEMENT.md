# When a levy reimburses only one of several displaced funds

A higher local-option claim can improve the initiating fund's cash position
without creating any new local-option tax revenue. The relevant question is
not whether there is a reimbursement rule, but which losses it covers.
This is a conditional accounting mechanism for the institutional lab:
an actor rewarded on its own net receipts can register a gain that does
not expand the shared fiscal base. It is not a test of government form
by itself, and the synthetic outcomes below are not estimated effects.

## Institutional evidence and what it does not show

[ORS 310.150(3), (5)–(6)](https://www.oregonlegislature.gov/bills_laws/ors/ors310.html)
sets the other-government category limit and reduces local options first,
proportionally when some room is available. Treat headroom here as the
applicable Measure 5 dollar cap minus fixed senior claims, floored at zero.
No use of billed taxes in a different category or of later collection
adjustments is implied.

[Portland's Resolution 37710](https://www.portland.gov/council/documents/resolution/adopted/37710)
names the Children's Investment Fund as the recipient of a budget
appropriation for compression attributable to the Parks option.
[The county tax-supervision commission's 2025 review, p. 7](https://www.tsccmultco.com/wp-content/uploads/2025-Portland-Parks-Levy-Review.pdf#page=7)
reports separate NERC modeled annual compression impacts: $823,000–$915,000
for the Children's Levy, $196,000–$218,000 for Metro Parks and Nature, and
$102,000–$114,000 for the Historical Society levy. These are forecasts
summarized by the commission, not measured changes to collections.
The ranges should not be added as if endpoints were observed together.
The resolution's named recipient does not establish that no other
transfers exist. The selective policy below is a counterfactual.

## Exact counterfactual

Hold the senior levy, cap and other claims fixed. Old local-option claims
are $80/$40/$40. Only the initiator's claim goes up, to $140. With $160
of room the old claims are paid in full and the new claims are scaled by
8/11. The initiator's gross assessment rises by $240/11, while each rival
loses $120/11. Combined local-option tax is still $160.

| Room | Which rival is made whole? | New combined tax | Initiator gain after transfers | Remaining rival losses |
| --- | --- | ---: | ---: | --- |
| $160 | Neither | $0 | $240/11 | $120/11 each |
| $160 | One | $0 | $120/11 | $120/11 for the other |
| $160 | Both | $0 | $0 | $0 |
| $180 | Both | $20 | $20 | $0 |

Here “new combined tax” means the increment over the old bill. The
last row is a control: full reimbursement does not prevent the
initiator from retaining genuinely new tax when the parcel has room.
The simulation uses exact rational dollars before any rounding. It does
not model actual parcel records, statutory rounding, take-up, mobility,
budget spending, fund-specific service values or government form.

[Lean](../lean/ParcelSelectiveReimbursement.lean) proves for any
finite list of nonnegative losses and payments no greater than losses,
represented in exact common-denominator units, that the initiator's net
increase equals the combined tax increase plus unpaid rival losses.
It also proves that at zero new tax, a positive net increase occurs if
and only if at least one displaced fund is shortpaid. Lean checks the
cash identities and exact examples, not the statutory interpretation,
Python implementation, or empirical assumptions.

Run `python -m empirical.regional_tax_base.parcel_selective_reimbursement` for
the [report](../empirical/regional_tax_base/parcel_selective_reimbursement_report.json). The Python tests
check it against a separate piecewise loss formula and direct headroom
arithmetic, including fractional reimbursement, zero headroom and
partly binding claims. A simulation that pays owners on net receipts
should retain the uncompensated losses separately rather than treat a
fund's net gain as an increase in system-wide resources.
