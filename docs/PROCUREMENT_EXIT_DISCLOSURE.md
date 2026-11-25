# When procurement disclosure makes exit a real sanction

The [project-link proof](PROCUREMENT_PROJECT_LINK.md) shows why public award prices can hide whether two awards are for distinct projects or one fragmented project. This assay asks what happens if credible findings reach either an enforcer or residents, and checks whether exit generates any actual loss for the source ruler.

## Matched three-jurisdiction experiment

The ruler in A chooses the lawful or fragmented procurement arrangement before observing the finding. The prices are identical and fragmentation has a private gain of 2.5 in this synthetic model. An audit finding is generated with probability 0.05 after the lawful action and 0.40 after fragmentation, including the chance of being sampled. The same finding may trigger a private penalty of 4, public disclosure, both, or neither. Finding, penalty payment and disclosure remain distinct steps. The ruler maximizes expected additive receipts net of penalty; no random draws are needed for the exact averages.

Three households in A stay unless a finding is disclosed. On a public finding, their positive net destination preferences are B then C, C then B, and B only. Each proposes in a fixed household priority order; a full destination rejects the application and the household tries its next choice if any. An admitted household settles immediately. Each completed move shifts 2 receipts from A to the destination; applications, rejected offers, and slots left vacant shift none. The assumed synthetic application policy does not observe remaining slots before applying. All cells use the same households, priorities, ruler payoff and opportunity costs; only enforcement, release, and receiving vacancies vary.

| Vacancies in B and C | Moves given a public finding | Neither channel | Private penalty only | Public exit only | Both channels |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0, 0 | 0 | +2.50 | +1.10 | +2.50 | +1.10 |
| 1, 0 | 1 | +2.50 | +1.10 | +1.80 | +0.40 |
| 1, 1 | 2 | +2.50 | +1.10 | +1.10 | **-0.30** |

The last four columns are the ruler's expected advantage of fragmentation over compliance. With two vacancies, each channel alone imposes a differential expected cost of 1.40; together they impose 2.80, enough to reverse the choice. With both destinations full, every household still applies after disclosure but no one moves. There is no additional exit cost, even though the private penalty still matters. A price-only negative control gives the same finding rate under both actions and retains the full 2.50 gain. A separate no-demand control keeps vacancies open but removes the move preference; the private penalty is again the only cost. In the successful cell, false findings also harm the lawful case: it loses 0.20 expected receipts and pays 0.20 expected penalty. The model does not take this to be socially desirable.

## What is proved and what is assumed

Lean checks the exact payoff difference for this one-period, common-finding model: private gain minus the difference in finding rates times the sum of the realized penalty and the receipts shifted by completed moves conditional on a finding. It also checks the equal-finding no-discipline result, the zero-move identity and the condition under which only the combined channels strictly deter. The separate Python assay checks fallback, capacity, conservation and exact event averages. Lean does not prove household preferences or the allocation implementation. The result is complementarity in the **action choice**, not a superadditive expected-cost interaction.

This gives one condition in which exit helps discipline a ruler and matched conditions in which it does not. It does not rank democracy, hereditary rule, or other regimes. The rule requires timely disclosure, credible information, responsive residents, actual receiving capacity, and source receipts that depend on residents staying. No country study supplies these synthetic parameter values. [Ghana](GHANA_AUDIT_TIMING_BENCHMARK.md) motivates keeping the stages separate; [Guatemala](GUATEMALA_PROCUREMENT_THRESHOLD.md) does not identify which awards, if any, were fragmented.

```sh
python -m validation.procurement_exit.assay
python -m unittest empirical.tests.test_procurement_exit -v
bash lean/check.sh
```

The [shared-stake extension](SHARED_RECEIPT_STAKE.md) replaces the separate
cash penalty with early removal from office. If both channels hit the same
continuation stake, their overlap can reverse the ruler's modeled choice.

The [review-window extension](PROCUREMENT_REVIEW_WINDOW.md) keeps the
separate cash penalty and tests what happens when residents cannot act
until a finding is confirmed, even though a late confirmation can still
trigger a fine.

The [informative-silence extension](INFORMATIVE_AUDIT_SILENCE.md)
distinguishes a favorable released finding from no report at all.
With a known selective release rule, silence can itself induce exit.
