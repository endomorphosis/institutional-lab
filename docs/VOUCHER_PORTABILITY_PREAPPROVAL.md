# Does the same voucher move clear the origin's funding gate?

A move may be affordable to the household and have a receiving agency
yet still encounter a preapproval funding ground at the origin. Holding
the eligible household, destination, and costlier proposed unit fixed,
changing who pays can change that ground. This extends the
[completed-move payer ledger](RECURRING_VOUCHER_PAYER.md) backward to the
approval stage. A move may clear this narrow funding check and still
never happen.

## Published policy evidence

- [24 CFR 982.355(c)(3)–(6)](https://www.ecfr.gov/current/title-24/subtitle-B/chapter-IX/part-982/subpart-H/section-982.355)
  requires the origin to ask the receiving public housing agency
  whether it will bill or absorb the household's voucher before
  approving the request. Receipt of the written payer choice matters
  separately from the proposed unit's cost. A notified absorption
  decision cannot later be reversed without the origin's consent.
  If billed and housing assistance payments (HAP) rise because of the
  move, the origin may deny on insufficient-funding grounds under
  [24 CFR 982.354(e)(1)](https://www.ecfr.gov/current/title-24/subtitle-B/chapter-IX/part-982/subpart-H/section-982.354).
  That subsection has a separate written HUD notification requirement
  within ten business days of determining such denials are necessary.
  Other grounds, eligibility, unit checks, and actual service are not
  decided here. Neither a plan to absorb nor issuing a voucher proves
  a lease, disbursement, reimbursement, or completed move.
- [Redding Housing Authority](https://www.cityofredding.gov/government/departments/housing/portability.php)
  posts a **June 2026** port-out shortfall notice for higher-cost
  jurisdictions whose increased HAP obligations it cannot support.
  The page separately describes its own **incoming** billing practice.
  The incoming statement says nothing about whether another receiving
  agency absorbs a particular household that leaves Redding. The
  notice supplies policy and month, not a day, a household denominator,
  amount of a shortfall, observed denials, or realized outcomes.

The [source manifest](../empirical/voucher_portability/preapproval_sources.json)
pins three HTML captures and section locators. It does not extract
observed applicant-level state; the numbers below are illustrative.
A source change is not automatically accepted as the pinned snapshot.

## Synthetic comparison

| Arrangement | Monthly HAP before → proposed | Origin shortfall if billed | Scoped funding ground |
|---|---:|---|---|
| Destination bills the origin | $800 → $950 | Yes | Present |
| Destination absorbs, same move | $800 → $950 | Yes | Absent |
| Billed, same cost | $800 → $800 | Yes | Absent |
| Billed, sufficient funding | $800 → $950 | No | Absent |
| Payer not verified | $800 → $950 | Yes | Unresolved |

The fixture reports whether the **billed, strictly higher HAP,
insufficient-origin-funding conjunction** holds. It does not turn a
permissive federal ground into a predicted denial. It does not infer
a shortfall from the household’s posted rent or a payer from either
city's general policy. If a fact is unknown the program evaluates
both Boolean completions; the 27 logical inputs split into 1 with
the ground necessarily present, 19 absent, and 7 unresolved. These
are pattern counts, not frequencies, probabilities, or marginal
effects. A confirmed absorption rules out this ground even with the
other two facts unknown. Unknown does not mean a negative answer.

[Lean 4](../lean/VoucherPreapproval.lean) verifies when the payer
switch changes this Boolean gate, both controls, and which partial
evidence allows the ground to be present. It proves no facts about
Redding applicants or the law beyond the premises encoded here.
A useful next calibration would link a dated payer reply and
before/proposed HAP quotes to a contemporaneous funding determination
and notice, approval/denial reason, and actual lease and payments.
Do not infer a governance or welfare ranking from this fixture.

```sh
python3 -m empirical.voucher_portability.preapproval
python3 -m empirical.voucher_portability.preapproval --source-dir ../source
python3 -m unittest discover -s empirical/tests -p test_voucher_portability_preapproval.py -v
```

For the distinct post-issuance observation stages, see the
[filing suspension and contract-clock fixture](VOUCHER_PORTABILITY_CLOCK.md).
