# Same first-bin survival, different successor-claim value

**Exact replay of a payoff model, not an enforcement estimate.** If the
chance a claim survives its first fiscal bin is 99.5%, treating risk as
newly drawn each bin is not equivalent to keeping a risk type fixed for
the life of the claim. Under the broader succession-link screen, this
distinction changes the modeled strict-restraint cutoff from one to as
many as three bins of conditional back pay. The stricter screen does not
clear the threshold even at zero delay in the scenarios tested.

## Match age one, then vary within-claim dependence

Use the [same matched historical clocks](SUCCESSOR_DELAY_SURVIVAL.md):
716 accessions, same- or next-year and same-year-only link screens, 45
fiscal bins, a 0.99 fiscal discount, hypothetical 9% retained stake and
$1.6M immediate gain. Both payment policies and all nine delays (0–8)
remain fixed. In particular any conditional arrears are valued at the
actual first eligible collection date, only for claims surviving to it.

- **Independent redraw:** Each bin draws the same mixture freshly,
  independently of past draws. Survival to age `a` is `m^a` where
  `m=0.995`. This exactly reproduces the earlier recurring-risk baseline.
- **Standing type:** Independently of the linked historical clock, draw
  one vulnerable or robust type for a claim and keep it. The robust type
  survives with probability one each bin; the vulnerable type has
  per-bin survival `p`. A share `w=(1-m)/(1-p)` is vulnerable, so
  survival to age `a` is `1-w+w*p^a`. Conditional on type, survival is
  absorbing with the stipulated constant per-bin survival.

Both profiles agree at ages zero and one. At later ages, surviving claims
in the fixed-type model increasingly come from the robust type. Equal
first-bin survival is not equal expected lifetime, equal later conditional
hazards, or equal cash received. This is one stylized two-type family
with a guaranteed-survival type, not a general result for correlated
enforcement or an estimate that robust claims exist.

## Conditional sensitivity

Latest tested delay with a strictly positive **lower expected** margin
under the broad link screen:

| Vulnerable per-bin survival | Vulnerable share | Forfeit | Conditional back pay |
| --- | ---: | ---: | ---: |
| 99.5% (homogeneous / redraw baseline) | 100% | 0 | 1 |
| 99% | 50% | 0 | 1 |
| 97.5% | 20% | 0 | 2 |
| 95% | 10% | 0 | 2 |
| 90% | 5% | 0 | 3 |

For broad links and conditional back pay, a two-bin delay goes from
**−$227** under redraw to **+$242** with the 97.5% vulnerable type (20%
of claims); at three bins the 90% vulnerable type (5% of claims) gives
**+$337**. That last scenario still falls **$110 short** with immediate
collection under the strict same-year screen. Values are rounded to the
nearest dollar; the archive retains exact fractions and both endpoints.
Positive here means the average expected loss clears the assumed gain
even at the lower allowed clock completion, not that every ruler would
be deterred, that every claim pays, or that a negative lower bound alone
implies a general strict incentive to deviate.

## What each kind of evidence supports

[Lean](../lean/PersistentClaimRisk.lean) proves the relevant scaled
geometric-loss inequality for all ages. Writing `1−x^a` as
`(1−x)(1+x+…+x^(a−1))` shows why, after matching the first-bin loss,
the smaller vulnerable survival rate gives the standing mixture no more
cumulative extinction than independent redraw. Nonnegative dated claim
receipts then preserve that ordering in the replay. The proof does not
certify the archive joins, parameter choices, reported numerical replay,
or actual enforcement.

The archival reign dates and terminal codes are historical observations;
the linkage screens, payment rules, risk types, retained stake and gain
are modeling choices. No enforcement probability or relationship between
claim type and political events was fitted. No society world was run, no
simulation default changed, and no regime ranking follows.

The [exact report](../empirical/succession/successor_persistent_claim_risk_report.json.gz)
replays without running a society world:

```sh
python3 -m empirical.succession.successor_persistent_claim_risk
python3 -m unittest discover -s empirical/tests -p test_successor_persistent_claim_risk.py -v
```
