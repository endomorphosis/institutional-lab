# How much of the inference from silence is needed?

The [matched-release assay](INFORMATIVE_AUDIT_SILENCE.md) treats residents as
fully Bayesian about missing audits. Here publication and physical vacancies
are unchanged. We vary only how strongly each resident cohort updates after
silence. In a separate replay we reconstruct published disclosure-game evidence
on interpretation. No parameter is fit from that experiment.

## Synthetic cutoff and distribution

Keep the prior at `1/2`. Under favorable-only release, silence occurs in
`12/31` of lawful rounds and `19/31` of split rounds, so the Bayesian
posterior is `19/31`. A cohort with attention weight `w` uses
`1/2 + (7/62)w` after silence, but fully updates on a published report.
The only published signal is favorable and never induces application at this
prior. The strict moving threshold `11/20` makes silence trigger a bundled
application iff `w > 31/70` (44.3%). At equality there is no application.

Let `q` be the probability of drawing a cohort above that attention cutoff.
The draw is independent of the ruler and audit; each draw selects one common
weight for the entire bundle. With two vacancies a bundle moves two residents
and transfers four receipt units. Expected lawful and split losses are
`(48/31)q` and `(76/31)q`. The ruler's net gain from splitting is therefore
`4/5 - (28/31)q`. Strict deterrence requires `q > 31/35` (88.6%); at equality
the ruler is indifferent.

| Attention across cohorts | Mean weight | Application after silence | Lawful receipt loss | Split advantage |
| --- | ---: | ---: | ---: | ---: |
| Everyone at one-half | 1/2 | 1 | 48/31 | −16/155 |
| Half the cohorts at zero, half at one | 1/2 | 1/2 | 24/31 | +54/155 |
| Everyone fully updates, no physical vacancies | 1 | 1 | 0 | +4/5 |

Mean attention alone cannot identify deterrence. In the polarized case
the lower lawful loss comes with weaker discipline. These are repeated draws
of entire cohorts, not independent resident types within one housing market.
The case does not imply a population threshold when individual movers
compete for vacancies. It also does not predict equilibrium selection:
the [endogenous-prior experiment](AUDIT_BELIEF_EQUILIBRIUM.md) addresses a
distinct question with full updating, and is not replaced by this fixed-prior
exercise. Lean checks the integer cross-products for both strict cutoffs,
boundary behavior and the same-mean reversal.

## Published disclosure-game replay

[Jin, Luca and Martin (2021), Table 1, p. 155](https://spaces-cdn.owlstown.com/blobs/429g2po3r7os09zfdjdagcaolhxs#page=15)
reports a five-state sender–receiver game. Draws closer to five are better;
senders can disclose the true draw or stay silent, and receivers guess the
draw. Use only the two random-role treatments, pooled across rounds. Subtract
each count of a revealed state from its total draw count to reconstruct
the state frequencies conditional on silence.

| Random-role treatment | Lowest two states among silent rounds | Actual silent score | Average guess after silence | Guess minus score |
| --- | ---: | ---: | ---: | ---: |
| No feedback | 824/1,014 (81.3%) | 1.802 | 2.283 | 0.481 |
| Repeated feedback | 576/675 (85.3%) | 1.680 | 1.897 | 0.217 |

Of the 0.386-point difference in the printed average guesses, 0.122 is the
change in the realized silent score and 0.264 the change in the guess-score
gap. This is an arithmetic decomposition of rounded means, not a causal
mediation analysis; the selection of silent rounds can itself respond to
feedback. The replay uses published aggregates rather than subject/session
data. It neither infers a distribution of attention weights nor translates
guesses on a five-state scale into migration probabilities or receipt units.
The paired model and table show why it is useful to distinguish what is
withheld from how people interpret the absence of a report.

```sh
python -m validation.audit_silence_attention.assay
python -m unittest empirical.tests.test_audit_silence_attention -v
bash lean/check.sh
```

The [within-market application follow-up](AUDIT_EXIT_JOINT_DEMAND.md) tests how joint demand and priority change those results when households apply individually.
