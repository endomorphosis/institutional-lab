# A faster agenda can serve one resident sooner and leave another out

The [agenda override assay](MATCHED_AGENDA_OVERRIDE.md) has capacity to
serve the new policy whenever it is ready. This follow-up holds dated
capacity fixed and tracks **who actually uses it**. One common provider
has an appointment on day 3, 5 and 6. Jurisdiction A's resident becomes
eligible on day 3 under the competent central scheduler, on day 5 under
veto plus executable override, and not at all under veto plus nominal
override. These are matched institutional counterfactuals for A, not
labels assigned to the three jurisdictions. B and C's residents are
already authorized for the same service and become eligible on days 3
and 5, respectively. All deadlines include the stated day.

## Same slots and rules, different residents served

Under a standing order with A ahead of B ahead of C:

| A/B deadlines | Central scheduler | Executable override | Central regional change |
| --- | --- | --- | ---: |
| 5 / 4 | A day 3, C day 5 | B day 3, A day 5, C day 6 | −1 |
| 4 / 4 | A day 3, C day 5 | B day 3, C day 5 | 0 |
| 4 / 5 | A day 3, B day 5, C day 6 | B day 3, C day 5 | +1 |

In the first row A moves forward two days, but B loses service. Even
the faster arm could serve all three: it can give B the first slot and
still serve A on its deadline. Using earliest-deadline priority does
exactly that in this row, and so does moving B ahead of A in the standing
order. A second day-3 slot lets both receive timely service immediately.
In the last row the faster arm can genuinely serve more: under the
override A is only eligible after its window closes. The nominal bypass
qualifies but does not open A's eligibility at all. Neither veto arm
disrupts B or C's authorization.

The [frozen grid](../validation/agenda_service_capacity/design.md) has
192 worlds and 576 traces. Relative to the executable override, central
scheduling gives A earlier service (including a change from none) in
34 worlds. In those 34, the region serves more people in 11, the same
number in 21, and fewer in 2. B or C loses a completion in 4 of the
192. There is no world where the central scheduler's **feasible
maximum** is lower; it is higher in 12. These are counts of constructed
settings, including null controls, not frequencies for actual
institutions. An unweighted count of appointments is not welfare.
The [full trace](../validation/agenda_service_capacity/report.json.gz)
also preserves dates and unused slots, so equal counts need not hide
delays or substitutions.

## Evidence, model, proof

- **Model:** The sole change between matched arms is the upstream
  route, which sets A's earliest service eligibility. Within the
  queue, priority and slot supply do not depend on route. Appointments
  succeed if assigned, slots expire if unused, and the feasible
  maximum assumes perfect knowledge of this fixed schedule. There is
  no endogenous staffing, cancellation, exit, strategic scheduling
  or whole-regime comparison. The central/override contrast still
  bundles assent with route delay.
- **Proof:** Lean preserves every feasible assignment and its number
  served when eligibility expands with the same deadlines and capacity.
  Three audited finite examples reproduce the opposite or tied
  results for the A-first unit-capacity queue. This is not a Lean
  proof of Python refinement, all dispatch rules, or empirical impact.
- **Evidence:** The [H.R. 82 payment audit](HR82_PAYMENT_DELIVERY.md)
  separates approval, dispatch, and recipient outcomes the source
  cannot establish. It sets none of this assay's clocks or priorities.
  Calibration would need matched operational eligibility dates, usable
  slots, dispatch rules, receipt timestamps and individual deadlines.
  No historical engine defaults or empirical fit changed.

```sh
python -m validation.agenda_service_capacity.assay > /tmp/agenda-service-capacity.json
gzip -dc validation/agenda_service_capacity/report.json.gz | cmp /tmp/agenda-service-capacity.json -
python -m unittest discover -s tests -p test_agenda_service_capacity.py -v
```
