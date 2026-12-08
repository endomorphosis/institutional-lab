# Feedback can improve transfer allocation even when rates are known

The [Nottinghamshire transfer funnel](NHS_TRANSFER_FUNNEL.md) reports
277 validated requests, capacity identified for 97, and 70 people
accepting alternative care. It supplies **only the two pool sizes** in
this experiment: 27 with identified capacity but no recorded acceptance,
and 180 without identified capacity. The groups are not known refusals,
and neither counterfactual response rates nor completed transfers
are observed. The [pinned official agenda](../empirical/nhs_transfer_funnel/sources.json)
is independently checked at PDF page 25.

## What changes in the synthetic model

In each latent world the numbers who would respond to an effectively
served opportunity are fixed. The two example worlds give (18, 30)
or (3, 120) in the two pools. Both counts and prior weights are
assumptions, not inferred from the NHS record. A fixed plan commits an
entire split across the pools before seeing outcomes. A feedback plan
can choose a pool again after seeing whether the previous action
produced acceptance. Both must spend the same number of actions and
start with the same probabilities. Equal action coverage does not
imply equal cost, capacity to deliver, or welfare.

Within a pool, the finite arm draws uniformly without replacement.
After a success, a known finite pool has one fewer responder and
one fewer available person. A separate IID arm holds each underlying
world's response probabilities fixed across draws; it removes
depletion but its repeated opportunities need not be distinct
patients. Both arms can learn which latent world is more plausible.
They cannot be subtracted to isolate a pure depletion effect because
the feedback distributions and optimal policies may also change.

## Exact results

All 32 matched cases (four response scenarios, four budgets, two
sampling modes) are in the [report](../validation/nhs_adaptive_allocation/report.json).
Feedback gains in 17 cases, ties in 15, and loses in none; these are
counts in the stipulated design, not empirical frequencies.

With equal prior weights and two finite actions, the fixed plan uses
the 180-person pool twice and expects **5/6** new acceptances. The
feedback policy also starts there but stays after a success and
switches to the 27-person pool after a failure. It expects
**4582/4833**, an improvement of **1109/9666**. In the matched IID
arm the gain is **25/216**. At eight actions the preferred first
pool flips to the smaller one in both modes. Feedback value
depends on the planning horizon.

A known-rate control sets both rates to 1/3 (9/27 and 60/180). With
two IID actions, no policy can improve on 2/3: there is no learning
and the opportunities do not deplete. In the finite arm, start in
the smaller pool. Switch after a success and stay after a failure,
which leaves probability 9/26 there. The exact expected count is
`1/3 + (1/3)(1/3) + (2/3)(9/26) = 79/117`, a gain of **1/117**.
This improvement cannot be attributed to learning an unknown rate.

## Limits and verification

The fairest comparator here is the best fixed split, not always
allocating to a preselected pool. Neither arm sees individual
propensities in advance. Immediate and accurate feedback, uniform
allocation within pools, equal action coverage, fixed willingness,
and no displacement or spillovers are assumptions. No actual
transfer, treatment, benefit or regime ranking is inferred, and
no simulation engine or default changes.

Python solves the finite decision tree exactly and an independent
replay propagates unnormalized world masses and checks every fixed
split. Lean proves the two-branch inequality that conditioning is
weakly advantageous and strictly so under crossing continuation
values with positive weights. It checks toy arithmetic, not the
Python optimizer, and the historical data validate only the margins.

```sh
python -m validation.nhs_adaptive_allocation.replay
python -m validation.nhs_adaptive_allocation.independent /path/to/notts-pidmas-2024.pdf
python -m unittest empirical.tests.test_nhs_adaptive_allocation -v
bash lean/check.sh
```
