# Feedback that arrives one choice late

[Run482](NHS_ADAPTIVE_ALLOCATION.md) allowed the next transfer
allocation to use the previous action's outcome. This test makes the
allocator commit to the next pool first. The old outcome then arrives
before the following choice. A hidden draw still depletes its pool
immediately in the finite arm, and the final actions still count even
if their outcomes cannot inform any further decision.

Both feedback arms and the best fixed split spend the same budget.
They have the same two pools, response worlds and prior weights.
The [Nottinghamshire source](NHS_TRANSFER_FUNNEL.md) supplies only the
pool sizes (27 and 180); the response worlds, the feedback clock and
the uniform draw assumptions are synthetic. A delay here is measured
in **choices**, not calendar time. It does not delay a treatment,
cancel an opportunity or change its value.

## Matched results

Across the [32 exact cases](../validation/nhs_feedback_delay/report.json),
one-choice delay beats the best fixed plan in 14 and falls short of
immediate feedback in 17. These counts overlap: 14 retain some but
not all of the immediate gain, three lose the entire gain, and 15
tie across all three policies. No gap is negative.

With two finite actions and equal prior world weights, immediate
feedback yields 4582/4833 expected acceptances. The delayed policy
has to commit both actions before observing either outcome, so it
ties the fixed optimum at 5/6. The loss is 1109/9666. With four
actions and the same prior, delayed feedback regains 441439/1720548
relative to the best fixed plan, but still loses 97785359/659830158
relative to immediate feedback. Even with both rates known to be
1/3, the four-action finite lag arm retains 59/2925 above fixed.
No delayed value appears in the matched known-rate IID control.

## Verification and limits

The compressed Python recursion accounts for the pending draw when it
branches. The independent replay instead tracks the physically
remaining stock and hidden outcome at each draw, charging rewards
when generated, and partitions its next information state by the
previous outcome only. It also checks the pinned Run482 report.
Lean proves conditional nested-set order, tie and gain-partition logic;
it does not verify the optimizer or calibrate the clock.

This is a stress test of information availability and response paths.
It is not a forecast of NHS acceptances, completed transfers, welfare,
or the performance of any regime. It excludes selective disclosure,
costs, capacity spillovers, and heterogeneous outcome timing. No
simulation worlds or defaults changed.

```sh
python -m validation.nhs_feedback_delay.replay
python -m validation.nhs_feedback_delay.independent
python -m unittest empirical.tests.test_nhs_feedback_delay -v
bash lean/check.sh
```
