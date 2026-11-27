# How much continuation loss would change the executive's choice?

[The cash-timing assay](DISCOUNTED_DIVERSION.md) leaves executive cash from
the first seven modeled ticks intact and values everything after those
ticks at zero. That is a useful baseline but does not test the full
owner-value mechanism in [Yarvin's proposed system](YARVIN_STABILITY_CLAIMS.md).
This bridge asks how large a **net terminal claim loss**, measured at
the next discount date, would have to be to reverse the ranking. It does
not assume removal destroys a title or assign a price to one.

Use the [same eight realized paths](SETTLED_AUDIT_FACTORIAL.md), with a
one-time paid diversion, audit on/off, and the one-shot exit gate on/off.
Compare each request with its matched no-request arm using only the
fixed onset executive's dated source-bank cash. Let `C` be the
request-minus-restraint discounted cash increment (tick 1 is exponent
zero). Let `L` be that executive's terminal claim under restraint
minus the corresponding claim under request. `L` may be negative:
a diversion need not reduce continuation value. Keeping realized
payments at exponents zero through six and putting the post-window
claim at exponent seven gives the request advantage:

```text
C - δ^7 L
```

At a positive discount factor the tie is `L=C/δ^7`. Strict restraint
requires a larger loss, not equality. At discount zero the continuation
term has no effect; in these paths the immediate unit remains strictly
valuable. For a closed sensitivity interval, the lower endpoint decides
whether restraint is strict everywhere, and the upper endpoint decides
whether the request is strict everywhere. Intermediate cases cannot be
reported as robustly strict. No endpoint or bound is estimated here.
If an analyst later uses a sale value that represents post-window
cash flows, those same flows must not also be added individually.

| Discount | Audited, exit on: terminal loss at tie | Other three conditions: loss at tie |
| ---: | ---: | ---: |
| 0 | Not applicable | Not applicable |
| 1/2 | 52 | 128 |
| 3/4 | 1.4120 | 7.4915 |
| 9/10 | 0.1769 | 2.0908 |
| 19/20 | 0.0653 | 1.4320 |
| 1 | 0 | 1 |

The limits in each positive-discount row form an **open interval**:
if the same stipulated loss is applied to all four contrasts and lies
strictly between the limits, only the audited exit-on case favors
restraint and the other three favor the request. At `δ=0.9`, for
example, a hypothetical terminal loss of one food unit is inside the
interval. A common loss is a matched sensitivity, not a result about
how those claims actually evolve. A common terminal **value** in both
arms would instead yield zero loss. At `δ=1`, the calculation still
assumes a finite supplied terminal value; it does not sum an
undiscounted infinite flow.

**Formal result.** Lean proves the strict comparison and both uniform
endpoint criteria in a common integer scale with a pre-discounted loss,
plus the open-interval comparison and an exact scaled witness. It does
not prove the engine produced the trajectories or determine a claim's
value. Python reads the pinned simulated timelines, reconciles receipt
components, and uses exact rationals to calculate thresholds. A
separate test works backward through the two cash timelines with a
terminal value and verifies the ties without using the forward
difference formula.

**Evidence limit.** This is a conditional revaluation of one
constructed model restart, not a new sample, an ex ante decision
estimate, or an empirical valuation. No observed price, title
transition probability, or discount rate is supplied. The seven-tick
record and one-shot migration design carry the original assay limits.
The thresholds identify what a later, independently grounded ownership
and continuation model would have to explain before calling
the cash-only ranking a result for or against Yarvin's mechanism.

```sh
python -m validation.terminal_claim_threshold.assay
python -m unittest discover -s tests -p test_terminal_claim_threshold.py -v
```
