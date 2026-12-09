# A majority, a vote, and a delivered service are different

A competent central scheduler delivers sooner when it acts. When the
scheduler refuses, the same coalition can still secure the same service
through an executable override, but a rule it cannot invoke earns no vote.
This [matched synthetic assay](../validation/matched_agenda_override/design.md)
asks which stage stops the policy. It is not a comparison of observed regimes.

All three counterfactual jurisdictions face the same proposal, five voter
positions, operating readiness, and deadline. At three Yes positions and
with a ready service, the full traces are:

| Agenda arrangement | Petition qualified | Agenda access | Vote and passage | Service starts |
| --- | ---: | ---: | ---: | ---: |
| Central scheduler acts | Not used | Day 1 | Day 2 | Day 3 |
| Central veto; executable override | Day 1 | Day 3 | Day 4 | Day 5 |
| Central veto; nominal override | Day 1 | No | No | No |

At an inclusive day-4 cutoff the first two have passed the same policy,
but only the centralized arm has delivered it. At day 5 both have
delivered; a strictly-before-day-5 rule would still exclude the override's
delivery. Below three Yes positions the central arm records a rejected
vote and neither bypass qualifies. If the common operating readiness flag
is off, there can be passage but no delivery. The prospective trace keeps
later events even when the observation window closes first.

The [exact report](../validation/matched_agenda_override/report.json)
crosses four deadlines, four Yes counts, and two readiness states (32
worlds, 96 cells across three arms). It preserves filing, qualification,
agenda access, voting, passage, and service in every cell. Across the 32
selected worlds per arm, the inclusive deadline counts for passage and
delivery are respectively **12 and 6**, **8 and 2**, and **0 and 0**.
These are grid counts, not probability estimates.

## What this tells us about executive authority

The first comparison gives capable centralized action its due. It does
not isolate the cost of the veto separately from the delay of using a
different route. The last two arms have the same veto and support, and
differ only in what happens after qualification. Even that difference is
a model input, not a result about how an executive, coalition, or operator
would behave. The model does not endogenize enforcement, include credible
exit and migration, value competing proposals, or estimate costs or welfare.

- **Evidence:** The [single House route replay](HOUSE_DISCHARGE_EXECUTION.md)
  distinguishes threshold, discharge, rule adoption, and bill passage.
  The [closed cohort](HOUSE_DISCHARGE_COHORT.md) distinguishes passage
  under a different procedure from execution of the petition itself.
  Neither observes delivery for this exercise. Those studies motivate
  separate stages, not the simulated clocks, probabilities, or majority rule.
- **Model:** The held-input stage transitions track a single proposal through
  the three arrangements and both observation boundaries. No equilibrium
  or causal estimate is computed.
- **Lean:** Eight declarations check gate logic, the synthetic clocks,
  readiness, and inclusive/strict distinctions. They neither verify the
  Python implementation nor formalize real House rules or actual governments.

```sh
python -m validation.matched_agenda_override.assay | cmp validation/matched_agenda_override/report.json -
python -m unittest tests.test_matched_agenda_override -v
bash lean/check.sh
```
