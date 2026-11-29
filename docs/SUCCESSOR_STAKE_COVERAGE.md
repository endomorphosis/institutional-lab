# Can post-office financial incentives survive without a family handover?

The [one-successor replay](SUCCESSOR_CLOCK.md) assigned the outgoing
decision-maker a retained stake only when an archived terminal row coded
a close-family successor. That restriction puts a channel that could
also exist through a contract or office-independent claim behind a
kinship gate. Hold the historical clocks and modeled fiscal loss fixed;
vary only which terminal codes permit assumed post-office exposure.

The [historical succession archive](https://www.journals.uchicago.edu/doi/abs/10.1086/715065)
records tenure timing and a close-family successor indicator. Of 716
reigns observed from accession, 702 have an observed terminal code:
482 are marked close-family and 220 are not. Code zero is **not** proof
of a non-kin transfer, a successful handover, or a nonhereditary
constitution. Missing terminal records are not treated as code zero.

Use the same next-numbered, accession-observed reign screen as the prior
replay, with same-or-next-year and same-year-only versions. For each code,
allow zero to the full remainder when there is no qualifying link. A
linked, right-censored successor contributes at least its observed
remainder. For missing outgoing endings, the lower endpoint stops at
the observed reign length with no post-office exposure; the upper
endpoint runs in office through the cap. These are completion scenarios
under the model, not reconstructed historical timelines.

Let `B` be the modeled loss during office, and `F` and `O` the additional
loss when a full retained share applies to the close-family and other-code
sets, respectively, all per accession reign. At assumed shares `f` and
`o`, the loss becomes `B + fF + oO`. In a comparison at the **same**
completion, adding coverage beyond close-family increases modeled loss
by `oO`, not by subtracting independent loss intervals. Compare the
family-only, code-zero-only, and equal-share cases against the same
illustrative $1.6M deviation gain; the decision is strict, with ties
left unresolved unless all completions tie.

## Results under the modeled payoff

| Fiscal clock and discount | Strict restraint above: family only | Code zero only | Equal share across both |
|---|---:|---:|---:|
| 45 bins, 0.99, same or next year | 11.64% | 30.19% | 8.40% |
| 45 bins, 0.99, same year only | 11.89% | 33.22% | 8.76% |
| 89 bins, 0.99, same or next year | 5.96% | 18.93% | 4.53% |
| 45 bins, 0.95, same or next year | none ≤100% | none ≤100% | none ≤100% |

Thresholds are rounded; the report retains exact fractions. At the
45-bin, 0.99 main setting, 215 code-zero endings leave room before the
cap. Of those, 189 meet the link screen (171 same-year and 18 next-year),
and 187 have an observed successor terminal row. With a 9% share, the
family-only loss spans $1.587M to $1.628M, straddling the $1.6M gain.
Applying the same share to both codes raises the range to $1.604M to
$1.650M. At the same completion, the additional code-zero coverage adds
$16,800 to $22,178. The result also clears the gain under the stricter
same-year link screen, but at the 0.95 discount even full coverage
leaves deviation strictly favorable in every allowed completion.

Lean proves that the paired baseline and family terms cancel and that
nonnegative shares preserve the endpoint bounds, and checks the 9%
comparison using supplied integer period counts. It does not validate
the source coding, prove that archival links identify actual transfers,
or establish ownership, behavior, or the causal effect of a regime.
Calendar years are mapped to modeled fiscal bins for this sensitivity.
The new comparator does not simulate another regime or measure actual
post-office financial stakes; its role is to distinguish assumed
financial continuity from kinship on the **same** historical clock.

```sh
python -m empirical.succession.successor_stake_coverage
python -m unittest empirical.tests.test_successor_stake_coverage -v
```
