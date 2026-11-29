# Does the retained claim survive long enough to deter deviation?

The [matched successor test](SUCCESSOR_STAKE_COVERAGE.md) found that a
9% hypothetical post-office stake applied to both observed successor
code groups could deter a modeled $1.6M deviation. It assumed the stake
remained collectible for the entire eligible successor window. Test
whether the result survives a chance of losing the claim after leaving
office, without changing the nominal share, fiscal discount, records or
link screens.

Use the same 716 accession reigns and 45-bin cap. Use the prior
same-year or next-year link and its stricter same-year version. Keep
the in-office payoff and fiscal discount `q = 0.99` fixed. For an
outgoing horizon of `h` bins and a post-office period with zero-based
index `t ≥ h`, the elapsed post-office period is `a = t − h + 1`.
Compare two hypothetical exposure rules at the same parameter `p`:

- **One-time realization:** collect the share with probability `p`
  for the whole otherwise eligible window; each period gets weight `p`.
- **Recurring survival:** the conditional probability the claim
  survives to a further period is `p`, including the first eligible
  period. If extinguished it does not revive, so period `a` gets
  weight `p^a`. These are assumed marginal survival probabilities,
  not estimated enforcement rates.

In both cases the expected post-office loss for a covered period is
the same public tail loss times `0.09 × q^t` times the corresponding
survival weight. This is risk-neutral expected loss, not certainty of
payment. The covered periods still come from the matched clock, not
from a new migration or tenure simulation. An unlinked record may add
zero to the full eligible remainder; a censored linked successor has
its observed remainder as a lower bound. Missing outgoing terminal
rows are not assigned successor codes. All weights are nonnegative so
the same completion endpoints still bound expected loss. At full
survival, both code-stratum slopes reconcile exactly to the prior run.

## Sensitivity results

| Link screen | One-time realization, first grid point with strict restraint | Recurring survival, first grid point with strict restraint |
|---|---:|---:|
| Same or next year | 93.3380% | 99.3710% |
| Same year only | 97.2952% | 99.7527% |

At 99% one-time realization, the lower bound still clears the $1.6M
gain by about $3,419 or $987, respectively. At 99% recurring survival
the lower margin instead falls to about −$2,183 or −$4,390, and both
tests become completion-dependent. At 99.5% recurring survival the
main screen clears the gain by $791 but the stricter screen does not.
The result at 100% survival is the prior 9% comparison. These are
bounds across the stipulated clock completions for *expected* monetary
loss at fixed assumed survival, not across realized payment paths.

The report brackets strict restraint on an exact one-per-million grid:
the last grid point with lower loss no greater than the gain and the
first at which it exceeds the gain. It separately brackets when
strict deviation across every completion stops (upper loss at least
the gain). The formal Lean checks establish monotonicity of the
fixed-weight numerator and per-period dominance by one-time realization
when `0 ≤ p ≤ 1`. The archived histories supply clock counts, not
financial exposure, enforceability, the relevant discount rate or a
causal comparison of regimes. The difference between the policies is
financial persistence, not a change in how historical successors were
coded. The [collection-delay comparison](SUCCESSOR_COLLECTION_DELAY.md) keeps survival fixed and instead varies when retained payments can be collected.

```sh
python -m empirical.succession.successor_claim_persistence
python -m unittest empirical.tests.test_successor_claim_persistence -v
```
