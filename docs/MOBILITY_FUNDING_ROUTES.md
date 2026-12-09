# Crossing a county boundary is not the same as changing who pays

## Institutional evidence

The [Home Forward March 2026 Section 8 administrative plan, pp. 1-19–1-24](https://www.homeforward.org/wp-content/uploads/2026/05/Section-8-Admin-Plan-March-2026.pdf#page=65)
reproduces a board resolution and a signed agreement between Home Forward
and the Housing Authority of Clackamas County. The agreement took effect
in July 2012. Its design allows the issuing agency to keep administering
its Housing Choice Voucher at an eligible address in the other county
and retain its federal administrative fee. The host generally handles
inspections, with a separate annual reconciliation for excess inspections;
local payment standards still apply under the agreement. The initial
cross-absorption of some existing cases was a transition rule, not the
funding route for future moves. The plan describes the authority and
terms, not implementation volumes, current applicability to an
individual, actual fees, or settlement.

Separately, [HUD PIH 2026-12 Rev 2, Appendix B II.E](https://www.hud.gov/sites/default/files/hudclips/documents/PIH-2026-12.pdf#page=48)
directs an agency with a confirmed shortfall to stop absorbing new
incoming portability cases and bill their original agencies instead,
while continuing to allow portability. [PIH 2016-09 §15.a](https://www.hud.gov/sites/documents/16-09pihn.pdf#page=37)
does not permit a shortfall at the original agency to cancel or delay
payments on existing billing arrangements. These are obligations, not
evidence of payment. [Montgomery County's HOC update](https://www.hocmc.org/housing-opportunities/housing-rental-assistance-programs/housing-choice-voucher-program/housing-choice-voucher-program-update/)
separately says most new voucher issuance is paused, incoming vouchers
are not being absorbed, and existing households can still relocate.
That is an agency report, not a joined case/payment ledger. No shortfall
rule is extrapolated to override the regional agreement here.

## Exact synthetic comparison

Take one already completed geographic move, with a matched landlord,
rent, $100 HAP obligation, due date, and host inspection. Assume each
route is available in its counterfactual and all required cash clears
in time. In ordinary billing, the original budget covers the claim
even though the receiving agency administers and pays the owner.
Absorption switches the voucher to the host's own budget. In the
reciprocal case the issuer keeps both administration and the direct
HAP payment. This is a county crossing, not necessarily an exit from
the voucher administrator's service area.

| Route | Voucher administrator / owner payor | HAP budget | Origin-to-host HAP claim | Owner paid at due |
| --- | --- | --- | ---: | ---: |
| Ordinary billing | Host | Origin | $100 | $100 |
| Absorption | Host | Host | $0 | $100 |
| Reciprocal administration | Origin | Origin | $0 | $100 |

The same relocation and owner payment thus leave different exposure
for the original office. In a separate illustrative accounting layer,
with a $50 origin administrative award and a $10 ordinary billing fee,
voucher-period accrual before labor is $40 under billing, $0 under
absorption, and $50 under the reciprocal route. That is not economic
profit or a measured sanction. An annual interagency inspection
reconciliation is kept in its own field rather than treated as monthly
HAP, an administrative fee transferred to the host, or a family fee.

A confirmed host shortfall in the ordinary comparison changes
absorption to billing, not the already given residence. If a valid
$100 payment is late, the host may still pay the owner in full from
its own available $100, with the interagency claim still fully open.
With only $80 of available host funds the same late bill leaves the
owner $20 short at the deadline. The comparison isolates receipt
timing and usable bridge cash, not whether an agency legally can
delay. It does not infer a disbursement from a posted claim.

## What this tests, and what it does not

An exit count by itself does not identify a loss of budget authority,
fee accrual, or administrative control at the incumbent. A theory
in which exit disciplines institutions has to specify which of those
objects actually leaves and what value the incumbent places on it.
The opposite case is preserved: absorption really does switch the
budget and the administering agency in the model. The same resident
can move under either setting. The model contains no selection among
routes, equity or labor-cost estimate, data on mobility elasticities,
or causal evidence about political regimes or Yarvin's thesis.

Eight Lean 4 declarations check only typed route distinctions,
same-payment ambiguity, exact claim/receipt bounds, the late-host
buffer condition, and the ordinary shortfall switch. They do not prove
that the code captures real institutions or that any agency paid.
The raw agreements ground route availability and obligations, not the
hypothetical amounts or outcomes. For calibration, collect linked
residence, originating and inspecting offices, due/applied HAP, matched
aggregate inspection fees, and actual funding receipts; keep the
period and unit of observation explicit.

Replay: `python -m validation.mobility_funding_routes.assay`,
`python -m unittest empirical.tests.test_mobility_funding_routes -v`,
and `make check`. Set `MOBILITY_FUNDING_SOURCE_DIR` to a directory with
the three published PDFs spelled as in `assay.py` for the pinned
source test. Neither PDF nor OCR text is distributed here.
