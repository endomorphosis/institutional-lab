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

## Same eventual replacements, different incentives

The [optional waitlist](../institutional_lab/boundary_waitlist.py) layers
application persistence over the prior movement ledger. Capacity-blocked
applicants have first priority next window, in order of receipt. They have a
last eligible window and an individual minimum offer. A below-threshold offer
permanently drops the application (a later application must be explicit);
equality still qualifies. Crossing fees apply only to executed moves. An
unaffordable attempt does not bank priority or borrow money. The offer is a
stipulated score evaluated separately from the crossing fee, not a cash
payment or a model of optimal searching. The original no-queue behavior is
unchanged.

Re-use the opening roster, departure requests, dated applications, and unit
receipts above, with the same 25% illustrative premium. Hold application
willingness constant in the timing comparison:

| Extraction arm | Focal stock by window | Gross exits / admissions | Three-window extract minus reform score |
|---|---:|---:|---:|
| Immediate vacancies | 4, 4, 3 | 3 / 2 | +1.75 |
| Opening vacancies only, waitlist carries | 3, 3, 3 | 3 / 2 | −0.75 |

Both arms have **exactly the same final locations by identity**, liquid
holdings, aggregate spending, and empty queue. Thus even a matched endpoint
table plus gross event totals cannot distinguish these arms. The waitlist
preserves eventual replacements but loses the receipts from temporary
vacancies. A common terminal value depending only on that terminal state
adds equally to the two extraction arms; a nonzero terminal value relative
to reform can still alter the policy comparison, which here omits it.

[Lean proves](../lean/OpenEndpoints.lean) the sign reversal for any
nonnegative window weights with positive first weight at least as large as
the third. At the constant delayed occupancy, the exact receipt premium
needed to tie reform is one third for any such weights. The mathematical
results use the displayed stock paths and illustrative rates, not estimates
or proofs that a real proprietor orders policy this way.

A separate offer-withdrawal check lowers the second-window offer while
holding the exit schedule and delayed capacity rule fixed. The queued
applicant leaves the list despite an available slot, and the new applicant
also withdraws. Extraction's stock then follows 3, 2, 1 instead of 3, 3, 3.
This is a distinct applicant response, not a vacancy or affordability event.

[Exact traces](../validation/boundary_waitlist/report.json). Replay and audit:

```sh
python -m validation.boundary_waitlist.assay
python -m validation.boundary_waitlist.independent_review
python -m unittest empirical.tests.test_boundary_waitlist
```

## Same movement paths, different contribution bases

The [cash-limited levy](../institutional_lab/boundary_levy.py) is a second,
independent accounting layer. It assesses residents by closing location and
their stipulated individual base, and moves up to the amount owed from
that person's finite fiscal account to the named jurisdiction. Unpaid
amounts are logged and do not accumulate as arrears. Balances and
collections conserve cash exactly. A crossing fee uses the separate
pre-existing transport wallet. No fiscal funds are created by assessment,
no receipts are charged outside, and there is no equilibrium response of
the route or the tax base to the fiscal ledger.

The exact simulation uses the immediate-refill pattern above. All
incumbents have base 40. Extraction collects one quarter of base;
reform one fifth. Fiscal accounts start at 32 each, which is enough
to pay all assessed levies in these three windows. The same identities
leave and enter at the same times under extraction in both cases. A
permutation swaps two bases of 40 and two of 20 among four initially
outside people. Only the first two apply, so neither the initial
distribution nor any movement count reveals which base is recruited.

| Entrant base | Reform cash, three windows | Extract cash, three windows | Extract minus reform |
|---|---:|---:|---:|
| 40 each | 96 | 110 | +14 |
| 20 each | 96 | 85 | −11 |

This is a sign reversal in **collected fiscal cash**, not a claim about
profit, welfare, productivity, market income or preferences. In this slice
the modeled policy selector compares collections at equal nonmodeled costs.
The extraction occupancy path remains 4, 4, 3. At these rates, when cash
caps do not bind, [Lean](../lean/OpenEndpoints.lean) verifies the
break-even: with incumbent base `I` and entrant bases `A,B` in order, extraction
strictly raises collections iff `5*(3*A+2*B) > 18*I`. With equal entrant bases
this means strictly above 72% of incumbent base. The first entrant matters
more because they pay in one additional window. If liquidity caps bind,
use the transfer ledger, not this threshold. Lean also verifies the
scaled integer cash-cap conservation identity, not the Python execution.

This provides a reason to distinguish filing-unit flows from aggregate
fiscal composition. It is not a mapping from IRS AGI to taxable base,
actual collections, or individual income. Transport and tax accounts are
separate by assumption, not a claim about budgets outside the model.

[Exact trace](../validation/boundary_fiscal_mix/report.json). Replay and audit:

```sh
python -m validation.boundary_fiscal_mix.assay
python -m validation.boundary_fiscal_mix.independent_review
python -m unittest empirical.tests.test_boundary_levy
```

## When the owner can choose the order of admission

The [priority experiment](../validation/boundary_priority/assay.py) holds
the outside pool fixed and lets the decision-maker choose the order of
four synthetic applicants who apply at the start. All accept the same
offer through window 3. There is one affordable exit and one immediate
admission per extraction window. Exactly one applicant never enters.
Reform stays full, so admits none. The only change *among extraction
arms* is which outside person fills which vacancy; all 24 orders produce
the same occupancy sequence (4, 4, 4) and gross flows (3 out, 3 in).

Applicants' assessment bases are 48, 36, 16, and 8. Their respective
stipulated gains from each window of access are 1, 2, 9, and 8. These
are separate synthetic numbers, not income proxies for welfare. Cash
settles by person using the previous ledger; no payer hits a cash cap
in this fixture. The access score sums incremental applicant gains only,
not incumbent welfare, transfer balances, or an empirical utility index.

The selector maximizes actual model collections over all orders, subject
to an optional minimum total access score **if it admits a slate**.
The full reform site makes no admissions, so the constraint does not
apply to it. A reform authority need not in reality be unable to expand
capacity; the two modeled policy actions do not include expansion.

| Minimum access score for a slate | Best extraction cash | Reform cash | Choice |
|---|---:|---:|---|
| No minimum | 118 | 96 | Extract |
| 32 | 102 | 96 | Extract |
| 37 | 98 | 96 | Extract |
| 38 | 92 | 96 | Reform |
| 41 | 88 | 96 | Reform |
| 46 | No qualifying order | 96 | Reform only feasible |

The maximum access score is 45. The strongest still strictly profitable
extraction order has access 37. All 24 schedules and all 11 undominated
orders are retained; the labels above only compare the declared owner
objective. In this fixture, exit alone allows a cash-maximizing owner to
prefer particular replacements. A constraint on the benefits delivered to
arrivals reverses the incentive without a change in headcounts or total
moves *across the extraction arms*. This is an existence example, not a
housing selection rule or empirical conclusion about institutions.

[Lean](../lean/OpenEndpoints.lean) proves the ordering effect in the
linear, uncapped case: swapping which of two applicants spends more
windows inside changes the weighted base by the duration difference times
the base difference. If gains rank opposite bases, the same swap improves
the fiscal contribution while reducing the weighted access gain. The
enumerated alternatives and exact numerical threshold are checked by a
separate calculation, not claimed as a fully modeled policy equilibrium.

[Exact report](../validation/boundary_priority/report.json). Reproduce with
`python -m validation.boundary_priority.assay` and verify with
`python -m validation.boundary_priority.independent_review`.
