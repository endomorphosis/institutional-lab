# What makes a claim usable after exit?

Holding a title is not the same as being eligible for a particular
payment, having funds reserved for it, or receiving it in time to
use it. This optional fixture joins the
[household boundary ledger](HOUSEHOLD_BOUNDARY_LEDGER.md) to a single
issuer's claim batch. It does not modify native settlement or move
the outside household in the main experiment.

## Design examples, not calibration

[Sealaska's 2026 fall distribution](https://www.sealaska.com/stories/board-of-directors-approved-9-5-million-for-2026-fall-distribution/)
separates the ownership record date, the address or bank update
cutoff, and distribution day. Its [settlement trust FAQ](https://www.sealaska.com/stories/sealaska-settlement-trust-faqs/)
describes transfers from the corporation to a legally separate trust
and discusses distributions to Washington residents. Alaska's separate
[state Permanent Fund Dividend](https://pfd.alaska.gov/Eligibility/Eligibility-Requirements)
uses a residency requirement in the qualifying year and intent
to remain on the application date, with allowable absences.
Those are distinct institutional examples, not equivalent legal rights.
Our hypothetical residence gate is tested at each pending delivery
attempt; it is not Alaska's actual eligibility rule. The sources
provide no migration effect or distribution parameter. The separate
[Alaska year-end payment audit](ALASKA_PFD_SETTLEMENT.md) bounds
the gap between recorded eligibility and recipient-directed issuance
without linking it to migration or using it to fit this fixture.

## Matched fixture

Four equal slots, four units in the issuer bank, one competing debit
requested. The block or debit is funded in full or not at all against
that same cash. The issuer freezes payees at record date, before a
guardian and child may leave; residence, title, earmarks, and delivery
remain distinct. The other three payees stay locally reachable in all
arms. The household can fund its exit but has only four units left,
just enough for the arrival reserve without the return fee.

These selected rows hold the household departure fixed. The
[complete 16-cell trace](../validation/boundary_claim_channel/report.json)
also includes the staying control and all combinations of the gates.

| Claim block first? | Issuer-residence requirement? | Departed payee reachable? | Departed payee credit | Cash still reserved for them | Return fee fundable? |
|:---|:---|:---|---:|---:|:---|
| Yes | No | Yes | 1 | 0 | Yes |
| Yes | No | No | 0 | 1 | No |
| Yes | Yes | Yes | 0 | 0 | No |
| No | No | Yes | 0 | 0 | No |

Reserve-first blocks the one-unit competing debit. A residence
rejection returns the reserved unit to the original bank and closes
the award. Channel failure leaves that unit reserved and undisbursed;
the other three payees still receive theirs. Debit-first honors the
competing request but leaves only three units, below the complete
block. It does not issue an IOU. The budget contrast changes the
priority of spending, not the resources available to the issuer.

In a separate retry test, recovery of the payment channel credits the
same guardian exactly once on the advanced ledger. Their household can
then fund the return without creating a new person or restoring office.
A funded route is still not authorized automatically. The Lean results
check the reserve partition and the affordability threshold, not
simulator refinement. The fixture fixes the roster and models no
aging, outside earnings, receiving-site policy, adjudication, or
effect on willingness to move.

```sh
python -m validation.boundary_claim_channel.assay
python -m unittest discover -s empirical/tests -p test_boundary_claim_channel.py -v
```
