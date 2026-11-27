# Reciprocal library access has a separate payment ledger

The [service-sharing replay](PARTIAL_SERVICE_SHARING.md) treats the
resource costs of serving other jurisdictions as assumptions. Connecticut's
borrowIT CT program offers an observable, narrower analogue: participating
libraries lend physical materials to visitors holding borrower cards from
other towns. The [State Library's program description](https://libguides.ctstatelibrary.org/dld/borrowit/overview)
separates reported gross lending from positive net lending and describes
two equally funded pools. This is in-person reciprocal borrowing, not
interlibrary shipments, migration, or a sovereign regime comparison.

## Reconcile the reported counts and the expected awards

Transcribe the 190 library rows of the [FY2026 payment PDF](https://libguides.ctstatelibrary.org/ld.php?content_id=72702154)
as printed. The issuing page describes the figures as **expected** payments,
not bank confirmations.

| Printed or reconstructed ledger | FY2026 result |
| --- | ---: |
| Gross loans, printed header and sum of raw rows | 2,626,241 |
| Borrowed items, printed header and sum of raw rows | 2,657,476 |
| Positive net lending rows | 71 |
| Total positive net loans | 1,074,965 |
| Expected payments, sum of whole-dollar column | $703,638 |
| Printed budget per pool | $351,819 |

The positive-net-loan figures reproduce all 190 bonus cents amounts
by proportional allocation and cent rounding. The gross formula,
applied to gross counts as printed, misses 171 of the 190 rows.
Only one row, Waterbury's Silas Bronson Library, reports a net figure
different from lent minus borrowed. It shows zero gross loans, 25,803
borrowed, −20,470 net, and a $712.98 base payment. The listed net
implies 5,333 gross loans. Substituting that value **only in a separate
sensitivity** raises the gross denominator to 2,631,574 and reproduces
all 190 gross cents amounts. Lean confirms that 5,333 is also the
unique integer consistent with that one cent-rounded payment under
the stated fixed-pool and one-row assumptions. It does not establish
which source figure is correct. The CSV keeps the original zero.

The reconstructed gross rate is about $0.1337 per gross loan and the
bonus rate about $0.3273 per positive net loan. Sum the displayed
cents components and they differ from the joint pool by two cents.
This check does not reconstruct the process that converted those
components into the expected whole-dollar awards. Borrowed count exceeds
gross lent by 31,235 as printed and by 25,902 in the sensitivity. Do
not manufacture balancing flows or infer that these differences are
unserved requests.

## What this supplies to the model

The five largest expected awards account for 22.48% of the schedule.
In a descriptive counterfactual that allocates the same budget solely
by gross volumes under the one-row sensitivity, the five largest
shares sum to 16.04%. The 71 positive-net rows account for 88.03%
of scheduled dollars, versus 76.07% of that gross-only counterfactual.
The comparison holds the published activity fixed. It does not predict
changes in library participation, capacity, or behavior if the rules
change. Lean proves the fixed-pool share relationship separately.

A grant paid to a provider is a fiscal transfer, not a measure of
resources used or welfare gained. The State Library's [FY2025 impact
summary](https://libguides.ctstatelibrary.org/dld/borrowit/impact)
gives distinct program-level reimbursement and cost averages; those
are a different vintage and do not provide provider-level FY2026
marginal costs. Needed for a structural service-sharing calibration:
transaction-level comparable activity, measured labor or handling
costs, timing, and the unfilled or deferred requests. Neither the
allocation identity nor these data identify spare capacity, consumer
benefit, or a competitive regime effect.

[Source projection](../empirical/borrowit_ct/fy2026.csv) and
[exact audit](../empirical/borrowit_ct/report.json):
`python -m empirical.borrowit_ct.audit`.
The transcription keeps the source text-line numbers as navigational
aids. Independent SQL aggregation and Decimal rounding verify the
reconstruction from that pinned extract.

[Marginal fiscal incidence](BORROWIT_CT_MARGINAL_INCIDENCE.md) adds one
hypothetical loan at both endpoints and reprices the fixed pools.

[Accounting-unit sensitivity](BORROWIT_CT_AGGREGATION.md) holds loans fixed
and moves the positive-net floor from library row to displayed town label.
