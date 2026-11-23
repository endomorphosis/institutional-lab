# When do protected dividends compete with resident services?

The [outside claim-channel fixture](BOUNDARY_CLAIM_CHANNEL.md) shows
that a funded and delivered payment can make a return affordable.
But earmarking cash could displace a legitimate service, not just
ruler extraction. This assay measures that trade-off on a fixed set
of native budget states rather than assuming the displacement is free.

## Design

Replay the 16 audited-off, exit-enabled **cap-5** arms from
[the native receipts assay](NATIVE_CLAIM_RECEIPTS.md). Reproduce the
per-arm movement and departed-holder totals. For each of seven
settlements at the focal issuer, take the observed post-tax bank,
treasury reserve, actual stipend, governing-funding decision,
and native claim and residence state. Given that state, vary a
hypothetical spending ceiling of 4, 5, or 6. Retain the native
stipend, and compare buying one hypothetical one-unit service
or funding a complete four-unit claim block or both. The
hypothetical service replaces discretionary draws for this calculation.
It is not native diversion, a service outcome, or a calibrated cost.
There are no transfers between the 112 replayed windows or arms.

A paid block credits all slots in proportion, including any resident
slots. In the optimization below, the credit of interest is the
portion that would reach holders who already moved from the focal
issuer and still hold that slot. For the fixed-state comparison,
all living beneficiaries are assumed reachable, as in the native
cash channel. This traces earlier in-panel moves, not actual
out-of-system distributions.

## Results

| Spending ceiling on fixed states | Neither | Service only | Both affordable alone, not together | Both together |
|---:|---:|---:|---:|---:|
| 4 | 32 | 80 | 0 | 0 |
| 5 | 32 | 30 | 50 | 0 |
| 6 | 32 | 30 | 0 | 50 |

At ceiling 5, the highest-service point delivers 80 service units
and zero food units to departed holders. Giving claims priority
wherever a block fits leaves 30 service units and delivers 90
away-holder units across 50 blocks. That number is not 90 distinct
people. If at least 70 of the 80 service opportunities must stay
funded, the upper bound is 34 away-holder units. This hypothetical
oracle picks which windows lose service using the observed claim
composition; it is not a recommendation to forecast future migration
or prioritize away holders over residents. With a ceiling of 6,
both objectives fit on the same fixed states: 80 services and 90
away-holder units. The 32 closed windows still do not open.

The [full frontier](../validation/native_service_frontier/report.json)
sorts the mutually exclusive windows by their away-holder portions
after taking every compatible opportunity. An independent integer
dynamic program tries all four choices per window and reproduces the
reported frontier. Lean proves the local interval for a genuine
either-or choice: remaining authorized cash must cover the larger
request but not the sum. It does not prove a behavioral effect or
model refinement. The trajectories are intentionally **not** rerun
at different ceilings. New ceilings could change bank balances,
future office, taxes, exits, survival, and the value of the service
itself. The calculation is a repeated-window resource trade-off,
not evidence that more budget is available in a different run.

```sh
python -m validation.native_service_frontier.assay
python -m unittest discover -s empirical/tests -p test_native_service_frontier.py -v
```

For actual feedback under the opt-in rule, see the
[native block-protection experiment](NATIVE_BLOCK_PROTECTION.md).
It uses a resident cash rebate, rather than the hypothetical service.
