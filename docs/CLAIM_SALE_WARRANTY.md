# A funded shortfall warranty can restore discipline despite opaque pricing

The [action-dependent disclosure assay](ASYMMETRIC_SALE_DISCLOSURE.md)
shows that a competitive price can still fail to discipline a seller
when their action is not observed. This extension tests a different
mechanism: an enforceable warranty on the dividend after the sale.
The outcome being warranted must become verifiable even when the action
was not revealed before the sale.

## The same claim, with a funded payment

Hold the sale fraction `q`, the restraint dividend `H`, extraction
dividend `L`, and immediate private gain `G` fixed. The seller
pre-funds an escrow bond `B` before choosing the action. If the low
dividend is realized, the escrow transfers
`C = min(B, q(H-L))` to the buyer. If the high dividend is realized,
the seller receives the whole bond back. Any unused portion is also
returned. No funding opportunity cost or loss of liquidity is modeled.

Buyers price the bundle: `qH` if the high dividend is revealed, and
`qL+C` if the low dividend is revealed. On silence they pay the
conditional expectation of this same bundle. The seller keeps the
unsold dividend, receives the price, and loses the indemnity if paid.
A revealed low dividend therefore does not generate an extra seller
penalty relative to revealed pricing without insurance: buyers pay
more upfront by the same amount. On silence, a unilateral deviation
changes the amount due but not the market's quote.

The fully revealed extraction gap is still `G-(H-L)`. At pure
restraint the extraction margin adds the residual shortfall
`q(H-L)-C` times the chance extraction remains silent. At pure
extraction it adds the same residual times the chance restraint
remains silent. Competitive prices depend on the assumed extraction
probability, not the seller's unobserved deviation. Increasing the
funded amount can only reduce these endpoint gaps. Funding above the
sold dividend shortfall changes neither payout nor incentives.

## Executable fixture

H=12, L=5, G=4, q=3/4 as before. The largest payable amount is 21/4.

| Information | Funded bond | Equilibrium extraction probabilities |
| --- | ---: | --- |
| No pre-sale revelation | 0 or 1 | 1 only |
| No pre-sale revelation | 9/4 | Every probability in [0,1] |
| No pre-sale revelation | 3, 21/4, or 6 | 0 only |
| Reveal restraint 1/4, extraction 3/4 | 0 | 0, 27/32, or 1 |
| Reveal restraint 1/4, extraction 3/4 | 5/4 | 0 or 1; extraction is a weak equilibrium |
| Reveal restraint 1/4, extraction 3/4 | 3/2 | 0 only |
| Reveal restraint 3/4, extraction 1/4 | 0 | 5/32 only |
| Reveal restraint 3/4, extraction 1/4 | 5/4 | 0 only, weak at the endpoint |
| Reveal restraint 3/4, extraction 1/4 | 3/2 | 0 only, strict at the endpoint |

With no revelation, strict restraint needs a funded bond **above
9/4**, not merely a positive warranty. In both asymmetric fixtures,
a bond **above 5/4** leaves only strict restraint. Prior probabilities
here are equilibrium conditions, not forecasts or policy frequencies.

Lean 4 checks capped funding, transfer conservation, the endpoint
payoff identities, and monotonicity/full cover on a shared integer
scale. Python prices the conditional bundle and checks the equilibrium
set using exact fractions. Neither establishes that the escrow can be
funded, the outcome audited, or the incumbent compelled to honor the
contract. The benchmark is synthetic, changes no defaults, and does
not compare regimes or model dynamic stability. In particular,
liquidity costs and weak enforcement could make the warranty
infeasible; future calibration needs those quantities and actual
bond payment records, not the face value of published terms.

```sh
python3 -m institutional_lab.claim_sale_warranty
python3 -m unittest discover -s tests -p test_claim_sale_warranty.py
```

[Retained exact report](../validation/claim_sale_warranty/report.json).

The [Fannie Mae reporting benchmark](FANNIE_WARRANTY_STATUS.md) is an
external check on the measurement problem, not a calibration of this game:
published status totals and principal balances do not establish paid
indemnity or a cohort-level collection rate.
