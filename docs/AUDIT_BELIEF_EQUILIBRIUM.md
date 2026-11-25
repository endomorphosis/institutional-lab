# Audit silence when beliefs follow actual splitting

The [fixed-reference assay](INFORMATIVE_AUDIT_SILENCE.md) holds the prior at
one-half, where both policies publish half of the audits. When residents
anticipate how often the ruler actually splits, the same selective policy
no longer guarantees deterrence. The two policies remain fixed at their
reference settings, not re-matched for each outcome.

## Game

A ruler chooses lawful contracting or fragmentation (split) before the
audit. Splitting yields a private gain of `4/5`. The adverse-audit chances
are `1/20` under lawful contracting and `2/5` after fragmentation.
Publication is committed: the uniform rule releases either audit result
with probability `1/2`; the favorable-only rule suppresses adverse
audits and releases favorable audits with probability `20/31`. Residents
observe only the report or its absence, not the ruler's action.

The prior split probability is the ruler's actual mixed strategy. On
each supported signal residents update by Bayes. Their common application
bundle is strictly preferred above posterior `11/20` and rejected below.
At exact equality a public randomizer can select the entire bundle or
no applications. These are not independent household lotteries. With
one vacancy at each destination the existing allocation settles two
moves and transfers four receipt units on application; no applications
transfer zero. The threshold summarizes the residents' preferences,
and the settlement is inherited from the earlier assay rather than
optimized by households in a separate congestion game.

## Exact results

| Committed policy | Split prior | Apply after favorable | Apply after silence | Receipt loss if lawful |
| --- | ---: | ---: | ---: | ---: |
| Uniform | 1 | 1 | 1 | 4 |
| Favorable-only | 44/101 | 0 | 31/35 | 48/35 |
| Favorable-only | 209/317 | 4/35 | 1 | 64/35 |
| Favorable-only | 1 | 1 | 1 | 4 |

Under uniform release, the adverse signal also always induces
applications in its sole equilibrium. Favorable-only has no adverse
public signal under either ruler action. The lawful loss is a
counterfactual under certain splitting, not an observed lawful outcome.

The uniform gain minus the expected split-minus-lawful loss is
`4/5 - (7/10)(a-f)`, where `a,f` are application probabilities after
adverse and favorable reports. Thus the gain is strictly positive for
every resident strategy. The only equilibrium prior is one and every
supported message induces the same exit. Frequent exit does not imply
marginal discipline.

For favorable-only reporting, the corresponding gain is
`4/5 - (28/31)(z-f)`, with `z` the application probability after
silence. The prior where silence reaches the threshold is `44/101`;
the favorable signal reaches it at `209/317`. Below the first
threshold neither signal induces exit; above the second both do.
Between the thresholds only silence induces exit, so lawful contracting
strictly wins. At either tie, a resident lottery can make the ruler
indifferent. These are the two interior equilibria. Certain compliance
cannot be an equilibrium: at prior zero, neither supported signal
induces exit, and deviation pays. Since both ruler actions give positive
probability to every supported message, these endpoint deviations
require no off-path belief convention.

The report enumerates all intervals and breakpoints with exact rational
arithmetic and recomputes the report rate at each equilibrium. At zero
vacancies both policies have only the certain-split profile (applications
cannot produce moves or losses); the same reduced-form application
threshold is used in this negative control. The Lean characterization
checks the necessary and sufficient integer cross-product conditions for
both policies with two vacancies and supplies exact witnesses. The
rational encoding does not need a real-number library: the posterior
signs are linear in the prior, and away from the threshold points the
allowed application probabilities are exactly zero or one. No claim of
equilibrium selection or stability is made. These are model results,
not calibrated frequencies, estimates of actual migration, or a general
ranking of regimes. Without a tie lottery (always reject at equality),
the two mixed profiles in the table do not survive.
