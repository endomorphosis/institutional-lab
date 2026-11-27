# The timing of a cutoff can change whether a host honors a pact

The [repeated reciprocity test](RECIPROCAL_SERVICE_PERSISTENCE.md)
made refusal end the pact immediately. This follow-up changes only the
termination clock within each fixture. Conditional on being today's
donor, compare honoring forever against one refusal that avoids today's
cost. The latter branch keeps the same service rights **and obligations**
for the next T periods and then loses the pact permanently. There is no
extra refusal or renegotiation during that prefix. This is a specified
one-step deviation, not a model of all post-breach strategies.

## Check which service the refusal actually forfeits

Use the same per-period 38-unit transfer, donor cost C=3,800 and
recipient benefit B=19,000. Both branches share the same role process,
with persistence probability a and per-period discount d. If T=0,
refusing pays zero, as before. In general dates 1 through T cancel
in the comparison. The gain from honor is

```text
−C + d^(T+1) × expected pact value from the role at date T+1.
```

Start at the donor role at date zero. The probability of being the
donor at date T+1 is (1 + (2a−1)^(T+1))/2 in this symmetric chain.
The removed pact value is the corresponding average of the donor
and recipient continuation values. The expression includes any future
costs the donor would avoid as well as benefits it would forfeit.

## Two synthetic comparisons

With a=1/2 and d=1/2, roles reset to a fair draw after the current
period. The average continuation is 15,200, so the gain from honoring
is 15,200/2^(T+1) − 3,800.

| Future service periods after refusing | Gain from honoring |
| ---: | ---: |
| 0 | +3,800 |
| 1 | 0 |
| 2 | −1,900 |

Lean proves that a single period of continued service ties in this
fixture and any longer period strictly favors refusing. Longer notice
does not always make refusal more attractive. With deterministic
role alternation (a=0) and d=11/20, keeping the first future period
lets today's donor receive service. Keeping the second as well
requires that host to donate. Honoring loses to refusing with one
period of notice, but beats it with two. Lean checks this separate
exact sign reversal with the same cost and benefit; it does not claim
the change is monotone for a general process. Python checks both
against forward discounted payoffs, bounding the uncomputed tail.

## Notice in a real agreement is not necessarily a breach timer

The [Astoria City Council agenda text, §9.2, p. 178](https://d3n9y02raazwpg.cloudfront.net/astoria/5d0519bf-52d3-11f1-9b4d-005056a89546-089e1126-d9ec-4554-b307-f7c7a9b46d74-1788998399.pdf#page=178)
describes a proposed library agreement in which cooperative services
continue during 180 days of written withdrawal notice. Unless the
parties agree otherwise in writing, withdrawal then ends reciprocal
privileges and obligations for that party and leaves the pact intact
among the others. This is evidence of a contractual distinction between
notice and service loss, not proof of final execution by every party or
that one missed obligation starts the clock. No model period is equated
with a month or day. The rule, future obligations after a refusal,
discount and role process remain synthetic. There are no measured
compliance, welfare or comparative regime effects here.

[Exact report](../validation/reciprocal_service_grace/report.json):
`python -m validation.reciprocal_service_grace.assay`.

The [noisy monitoring follow-up](RECIPROCAL_SERVICE_MONITORING.md) keeps the
matching fair-reset fixture and varies false flags and refusal detection.
