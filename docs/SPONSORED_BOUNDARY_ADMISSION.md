# Who pays for admission across a boundary?

The outside-to-panel ledger already distinguishes a household's
ability to travel from the decision to admit. This optional companion
adds a third question: **which institution can and will pay for the
service the household needs on arrival?** It leaves the native
society engine and its default admissions unchanged.

In the US voucher program, HUD's [Moves and Portability guidebook](https://www.hud.gov/sites/dfiles/PIH/documents/HCV_Guidebook_Moves_and_Portability.pdf)
(sections 3, 4.3 and 5.9) describes the receiving agency either
administering the subsidy for the initial agency or absorbing the
household into its own program. This is a public example of separate
destination, payer and authorization. A dated [Georgia funding-shortfall
notice](https://dca.georgia.gov/public-notice/2025-07-30/participant-shortfall-notice)
effective June 23, 2025, describes a higher-cost portability restriction
and a route through documented willingness of the receiving agency to
absorb. These sources motivate the distinction, not any model parameter
or current determination about an applicant's legal entitlement.

## Mechanism and exact comparison

Fix a household already outside the panel, with enough food to move,
one seat for each household member, and route permission. The
household pays its own movement fee. The host separately funds intake.
Either the named previous sponsor pays the entire service cost, or
the host absorbs that cost in addition to intake. There is no split,
cross-subsidy without authorization, or newly created money. The
previous sponsor is a named counterparty, not an inferred entitlement.

Service costs three units and intake one, in synthetic food units.
Available cash means treasury cash **above** each site's reserve.

| Prior sponsor available | Host available | Prior sponsor pays | Host absorbs |
|---:|---:|:---:|:---:|
| 2 | 3 | Blocked | Blocked |
| 3 | 1 | Funded | Blocked |
| 2 | 4 | Blocked | Funded |
| 3 | 4 | Funded | Funded |

The host with three units cannot separately authorize three for
service and one for intake from the same account. Both debits draw
from that single bank. Likewise, total headroom across the two sites
does not imply that either approved, whole-cost assignment can pay.
The Lean result checks the two-mode funding condition; it is not a
proof about law, actual utilization, or the Python integration.

The [64-cell report](../validation/sponsored_boundary_admission/report.json)
includes closed capacity and unconfirmed cases. Admission revalidates
the quote on the current ledger, requires independent route and
sponsor decisions, and applies both debit accounts and movement
together. In the successful cases household food falls by the one-unit
movement fee. Public cash falls by four and the public service sink
rises by four. If a precondition fails, neither the accounts nor the
household move. The wrapper's immutable opening is a compare-and-swap
check on the caller's state, not distributed synchronization or signed
institutional consent.

This models a single-shot funded service, not a voucher, repeated rent
payment, housing search, waiting-list duration, or measured movement
effect. It separates host capacity, individual resources and payer
backing so a model need not treat denied continuation of a service as
a lack of private ability or willingness to exit.

Replay: `python -m validation.sponsored_boundary_admission.assay`.

A separate [funded-hold fixture](SPONSORED_ADMISSION_HOLD.md) tests
whether the payer's cash is still available when a quoted move occurs.

The [recurring payer fixture](RECURRING_VOUCHER_PAYER.md) separates
geographic exit from who bears the ongoing cost after a completed move.
