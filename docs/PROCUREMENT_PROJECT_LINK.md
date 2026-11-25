# Procurement caps need a trustworthy project link

A public ledger shows two direct awards, priced 90 and 60, under an inclusive per-project ceiling of 90. In one world they are separate projects, both eligible. In the other they are portions of the same project, with a total of 150, so the project is ineligible for the direct route. The award ledger is exactly the same. This is a stylized procurement rule, not a legal determination about particular awards.

Lean proves that neither the inclusive line checks nor **any rule applied to this public ledger alone** can distinguish the two worlds. That includes a rule that outputs a probability of charge rather than a binary decision. With an independently verified project link, grouping and summing is enough for this two-award example. The proof works for any two individually eligible prices whose sum exceeds the cap.

## Deterrence without assuming perfect evidence

Suppose an official can choose the fragmented arrangement instead of a lawful alternative for a private gain of `G`. An audit samples the case with common probability `q`. Conditional on sampling, it charges the fragmented case with probability `t` and the lawful alternative with probability `f`. A charge incurs the same penalty `L` in either case. Normalize the lawful payoff before charges to zero. Then

```text
lawful payoff     = -q f L
fragmented payoff = G - q t L
private gain net of differential enforcement = G - q (t - f) L
```

Lean proves both comparison directions, with strict preference for the lawful route only when `q (t - f) L > G`. Equality leaves a tie rather than guaranteed compliance. If the charge probability is a function only of the shared public ledger, it is the same in both worlds; more checks on the same information cannot offset a positive gain in this pair. An increase in detection that also raises false charges need not help either.

With synthetic `G=3` and `L=10`, the exact assay gives:

| Evidence policy | Coverage | True flag if sampled | False flag if sampled | Split advantage |
| --- | ---: | ---: | ---: | ---: |
| Public prices only | 1/2 | 3/10 | 3/10 | +3 |
| Project link, at indifference | 3/7 | 4/5 | 1/10 | 0 |
| Project link | 1/2 | 4/5 | 1/10 | -1/2 |
| Noisier project link, same detection | 1/2 | 4/5 | 3/10 | +1/2 |

The synthetic false-charge cap is 5% of lawful cases, or `q f ≤ 0.05`. For the better link, the feasible weak-deterrence coverage interval is [3/7, 1/2]; strict deterrence excludes its lower endpoint. With the noisier link, deterrence needs coverage at least 3/5 but the budget allows at most 1/6. No setting of coverage meets both. The Python assay solves these intervals exactly. Lean checks the payoff comparison, not sampling or error rates in any real institution.

## What to carry into a three-jurisdiction experiment

The [Guatemala benchmark](GUATEMALA_PROCUREMENT_THRESHOLD.md) documents price bunching at an inclusive legal ceiling, not verified splitting. [Chile](CHILE_AUDIT_DISTORTION_BENCHMARK.md) shows why scrutiny and the procurement route must be separate measurements. This proof identifies one missing observation: reliable membership of each award in a project, not just how close the price is to a cap. In a comparison across regimes, give all jurisdictions the same scope, evidence quality and penalty options before varying audit intensity or exit. Keep legitimate direct procurement, confirmed project fragmentation, follow-up and realized penalties as separate outcomes. The assay does not establish how reliably project IDs can be verified, what the official's lawful alternatives cost, or which regime does better.

```sh
python -m validation.procurement_project_link.assay
python -m unittest empirical.tests.test_procurement_project_link -v
bash lean/check.sh
```

The [exit and disclosure experiment](PROCUREMENT_EXIT_DISCLOSURE.md) tests
when a finding imposes an additional cost through completed moves into
two alternative jurisdictions, not just through a private penalty.
