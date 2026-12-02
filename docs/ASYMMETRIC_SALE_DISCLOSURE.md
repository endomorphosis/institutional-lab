# Which action becomes visible can change the sale equilibrium

The [symmetric disclosure assay](CLAIM_SALE_DISCLOSURE.md) assumed the
chance of public evidence was the same under restraint and extraction.
Relaxing that assumption changes how competitive buyers interpret silence.
It can leave both actions self-consistent or make only a mixed outcome
self-consistent, even without changing the ownership claim or receipts.

## Pricing and deviation

Keep the binding sale of fraction `q` of the future dividend. Restraint
produces `H`; extraction produces `L < H` and an immediate private gain
`G`. The seller collects only the retained part of the dividend and the
price of the sold portion, so the sale does not double-count the claim.
As before, there is no delay discount, default, or transaction cost.

Verifiable evidence reveals the action before the sale with probability
`vR` under restraint and `vE` under extraction. The rates are
exogenously specified and each is below one, so silence is possible
even in either pure strategy. Buyers pay the actual dividend per unit
of claim when the action is revealed; otherwise they pay the expected
dividend conditional on silence. For a market-consistent probability
`p` of extraction, the price on silence is

```text
K = [(1-p)(1-vR)H + p(1-vE)L] / [(1-p)(1-vR) + p(1-vE)].
```

A unilateral deviation still faces the market's same price if no
evidence appears. It changes its probability of obtaining that price.
If the market expects restraint, `K=H` and a deviating extraction has
advantage `G-(H-L)(1-q+q*vE)`. If the market expects extraction, `K=L`
and the extraction advantage is `G-(H-L)(1-q+q*vR)`. In between, the
incentive is affine in `K`, not generally in `p`. For strict opposite
endpoint signs there is one interior indifference price, and the two
positive silence likelihoods pin one matching prior `p`. Both pure
endpoints are checked separately and weak ties are retained.

## Executable results

With H=12, L=5, G=4 and q=3/4, the symmetric cutoff is 3/7. Swapping
the conditional rates around it changes the set of equilibria:

| Reveal under restraint | Reveal under extraction | Equilibrium extraction probabilities |
| ---: | ---: | --- |
| 1/4 | 3/4 | 0, 27/32, or 1 |
| 3/4 | 1/4 | 5/32 only |
| 1/4 | 1/4 | 1 only |
| 3/4 | 3/4 | 0 only |
| 3/7 | 3/7 | Every probability in [0,1] |

When extraction is more visible, an incumbent who deviates by extracting is likely to
lose the high quote, but an incumbent who switches to restraint is less likely to
escape the low quote. This permits both pure outcomes. Reversing the
rates makes each deviation attractive at the pertinent endpoint, so
neither pure outcome is supported. The mixed silent prices are 15/2
and 19/2 respectively. The model does not pick an equilibrium
when more than one is supported. These probabilities are not forecasts.

Lean 4 proves the pure-quote payoff formulas and the affine price
comparison over shared integer scales, and proves buyer break-even
given the cleared Bayes pricing equation. Numeric checks cover the
two mixed prices and the endpoint signs. Python solves the price
and Bayes steps with exact rational arithmetic; this is not a Lean
proof of empirical disclosure rates or dynamic equilibrium selection.

## Limits and calibration

This is a synthetic, one-shot pricing mechanism, not a new run of a
society model. The revelation rates depend on the action but are not
chosen by the seller. There is no strategic withholding, cost of
verification, rival intervention, repeat trade, price noise, or hidden
sale failure, and no assumption that political control can actually
be traded. These are one-shot equilibria, not evolutionary or dynamic
stability claims. Calibration would need action-linked evidence even
on cases that remained silent at the sale date; a pooled rate alone
does not identify the action-conditioned rates. No regime is ranked
and no model default changes.

```sh
python3 -m institutional_lab.asymmetric_sale_disclosure
python3 -m unittest discover -s tests -p test_asymmetric_sale_disclosure.py
```

[Exact retained report](../validation/asymmetric_sale_disclosure/report.json).

The [funded warranty assay](CLAIM_SALE_WARRANTY.md) separately tests
whether enforceable post-sale shortfall payments restore discipline.
