# Sale prices discipline owners only to the extent that they reflect the action

The [Yarvin stability specification](YARVIN_STABILITY_CLAIMS.md) counts
a sale value in place of the future receipts it capitalizes. This assay
asks when a sale price tracks the incumbent's action. It isolates a
case in which honest pricing by buyers and a credible residual claim do
not, by themselves, give the seller the full incentive of a longer horizon.

## One decision, a binding sale, and one later dividend

The incumbent commits to selling a fixed fraction `q` of a transferable
claim before choosing restraint or extraction. Restraint produces a
future distributable dividend `H`, extraction a lower dividend `L`.
Extraction also gives the incumbent an immediate private gain `G`.
Payment is after the decision but before the dividend; neither the
size nor completion of the sale can signal the action. This comparison
has no default, transaction costs, discounting, or additionally
counted sale value.

With probability `v`, a public, verifiable signal identifies the
action before the transaction. Otherwise the market sees silence;
its probability does not depend on the action. Risk-neutral buyers
pay per unit of claim. For a revealed action they pay its true
dividend. Given silence they pay `(1−p)H + pL`, where `p` is the
market-consistent extraction probability. Competitive execution
at expected value is assumed, including buyer participation at zero
expected profit. There is no silent quote if silence is impossible or
no claim is sold. If a deviating owner reveals the other action,
verifiable evidence still pins its dividend. A hidden deviation does
not change the public observation or its price schedule.

The seller gets the sale proceeds plus **only the retained dividend**,
and the immediate gain if extracting. The two actions obtain the
same price on silence, so comparing them gives extraction advantage

```text
G − (H−L)(1−q+qv)
```

The exposure is retained share plus the sold share for which the price
reflects the action. With no sale or fully revealing information, it
is one. When the entire claim is sold with no disclosure, it is zero.
The comparison is independent of the common silent price, but actual
seller receipts are not. A positive advantage supports extraction
(`p = 1`); a negative advantage supports restraint (`p = 0`); a tie
allows any mutually consistent `p` and quote without making `p` a
separate strategic commitment the owner can sell. Buyer break-even
is in expectation at the priced action mixture, not necessarily in a
counterfactual individual silent scenario.

## Executable result

Hold `H=12`, `L=5`, and `G=4` throughout; only the fraction sold
and pre-sale visibility change.

| Sold fraction | Reveal probability | Extraction advantage |
| ---: | ---: | ---: |
| 0 | 0 | −3 |
| 3/4 | 0 | +9/4 |
| 3/4 | 3/7 | 0 |
| 3/4 | 1 | −3 |
| 1 | 0 | +4 |
| 1 | 4/7 | 0 |
| 1 | 1 | −3 |

At a three-quarter sale in this fixture, strict restraint requires
visibility above **3/7** and strict extraction occurs below it. The
buyers at the opaque extraction equilibrium already price the low
dividend; the result does not require fooling them. Instead, choosing
restraint privately does not raise that same silent quote. This
preserves the favorable informed-market case as well as the failure
case under opacity.

Lean 4 proves, over common scaled integer weights, that a common
price cancels from the private comparison, derives the threshold, and
checks that buyer and seller receipts reconcile without counting the
same sold dividend twice. Finite regression examples check the three
distinct signs/threshold cases at the three-quarter sale. Python
uses exact rational prices and evaluates both counterfactual actions
at each quote, not a simulation of new society worlds. No engine
defaults change.

## What this does not establish

The fixtures are synthetic. They do not establish that actual
jurisdiction titles are credible, that non-disclosure is equally
likely under both policies, or that sales or public prices are
observable. The result would need a new model if the owner can
withdraw the sale, change its size, trade repeatedly, signal policy,
or use the sale to acquire control elsewhere. Calibrating it would
require separate observations of the retained exposure, which
information was public when a binding price was quoted, the
transaction, and later distributions. This is a financial incentive
comparison, not resident welfare, a regime ranking, or a causal
estimate.

```sh
python3 -m institutional_lab.claim_sale_disclosure
python3 -m unittest discover -s tests -p test_claim_sale_disclosure.py
```

[Exact retained report](../validation/claim_sale_disclosure/report.json).

The [asymmetric disclosure assay](ASYMMETRIC_SALE_DISCLOSURE.md)
relaxes the common rate and prices silence using action-dependent revelation rates.
