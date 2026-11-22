# Executable outside reservoir and vacancy refill

The opt-in [boundary step](../institutional_lab/boundary_mobility.py) keeps
a fixed roster of persons across three jurisdictions and an explicit
outside state. It is a runnable boundary submodel, not a fourth site added
to the integrated society engine. It adds no default behavior and has no
mapping to IRS filing units or annual time.

- Requests use the opening roster. An inside person may request to leave;
  an outside person may apply to one inside site. No identity can move
  twice in a window. Departed people can apply in later windows.
- Affordable exits settle first. Applications are evaluated in supplied
  order. A switch makes slots released by today's exits either available
  immediately or not until the next window. Rejected applications do not
  roll over automatically. No vacancy creates an applicant.
- Executed movements deduct an integer amount from the moving person's
  finite holdings. Rejections charge nothing. The cumulative spending
  sink, remaining holdings, paired identities, site capacities, and
  separate gross flows reconcile exactly. No births, deaths, within-panel
  moves, household formation, fiscal transfer, or inferred policy
  preferences are modeled.

## Three-window paired counterexample

All arms start with four focal incumbents, two persons in each of the
other jurisdictions, and two outside people. Extraction has a stylized
one-quarter endpoint receipt premium. It triggers one distinct incumbent's
exit in each window; reform triggers none. The outside people may apply
once each in windows 1 and 2, under **both** policies in an application arm;
no new applicant appears in window 3. Each resident contributes one
modeled receipt unit per window under reform, 1.25 under extraction.
Receipts are a separate score, not credited as resources or asserted as
welfare, taxes, ownership preferences, or a capitalized asset value.

| Paired boundary assumption | Focal stock under extraction | Gross extraction exits / admissions | Extract minus reform score | Owner choice |
|---|---:|---:|---:|---|
| No outside applications | 3, 2, 1 | 3 / 0 | −4.50 | Reform |
| Two applications; release vacancies immediately | 4, 4, 3 | 3 / 2 | +1.75 | Extract |
| Same two applications; only opening vacancies available | 3, 3, 2 | 3 / 1 | −2.00 | Reform |

Exit pressure is identical across the extraction arms. Replacement
capacity and phase order, not a different preference for leaving, reverse
whether losing incumbents disciplines this owner. In the second arm
unchanged stock in the first two windows hides real turnover; the third
exit is not filled because there is no third applicant. The delayed arm
rejects the first application rather than saving it in a queue, which is
part of the result. The independent ledger checks identities even when
net change is zero.

Different empirical studies motivate keeping the margins separate, not
choosing or calibrating this scenario: the
[April 2026 Multnomah Preschool for All draft, §§ 5.2–5.3](https://www.opb.org/pdf/ConwayIselinRork2026_1776369046481.pdf#page=26)
finds more consistent evidence for departures than arrivals, with an
inbound pre-trend and concurrent policy and pandemic shocks. The
[Indiana and Maryland study](https://www.journals.uchicago.edu/doi/10.1086/738165)
reports that larger tax increases reduced short-run departures, with
the negative arrival result significant only in Indiana. Neither identifies
the queue, capacity, willingness to move, or receipts in this model.
The historical sample, tax policy, and AGI estimates are not interchangeable
with its synthetic counts and rate.

[Lean](../lean/OpenEndpoints.lean) proves the single-site refill caps,
a full-site net-masking condition, and the corresponding strict decline
when released capacity cannot be used and exits occur. These are conditional
count results, not a verification of the Python engine or a regime ranking.

```sh
python -m validation.boundary_refill.assay
python -m validation.boundary_refill.independent_review
python -m unittest empirical.tests.test_boundary_refill
```

[Exact report and per-identity traces](../validation/boundary_refill/report.json).
