# Loss frequency and timing alone do not identify deterrence

[The terminal-claim assay](TERMINAL_CLAIM_THRESHOLD.md) values a supplied
loss at one date. This extension asks what happens when the probability
of an economic loss and the timing of its incidence are known separately,
but the records do not link them. It makes no engine change.

Take the previously realized audit-and-exit-on comparison: the request
adds exactly 0.08461 units of discounted source-bank cash at discount
0.9, before any additional claim loss. Consider an extra, hypothetical
one-unit claim loss under the request and none under restraint. The
resolution date is early (exponent 7) with probability 1/4 and late
(exponent 11) otherwise. In this example a loss, if any, takes
economic effect at resolution. The probability of loss is 1/4 in
both schedules. Only the association between loss and early resolution
changes.

| Joint schedule | Loss at early date | Loss at late date | Discounted advantage of request |
| --- | ---: | ---: | ---: |
| All losses late | 0 | 1/4 | +0.00615735 |
| Independent timing and loss | 1/16 | 3/16 | −0.00412304 |
| All losses early | 1/4 | 0 | −0.03496423 |

Positive favors diversion, negative favors restraint, and zero is a tie.
The independence assumption gets the sign wrong for the admissible
late-only schedule.

For marginal loss probability `p`, early-resolution probability `q`,
and joint mass `j`, the four cells are `j`, `p−j`, `q−j`,
and `1−p−q+j`. The sharp overlap bounds are
`max(0,p+q−1) ≤ j ≤ min(p,q)`. With amount `F`, discount `δ`,
and a `d`-tick gap, expected loss valued at the early date is
`F[δ^d p + (1−δ^d)j]`. It increases weakly with `j`, so both
extreme request advantages are achieved. Knowing both marginal
distributions still need not identify which action is preferred.

**Formal result.** Lean constructs the cells from feasible overlap
and proves sharp endpoint bounds for nonnegative integer weights on
a common scale. It checks an exact scaled witness with opposite signs.
Python turns the pinned model cash and stipulated discount into
exact rational values. An independent test enumerates finite joint
tables, discounts the early and late payouts individually, and
reconciles both extrema. The proof does not link contract language
to transitions or establish any empirical distribution.

**What would support calibration.** An [SEC-filed SiriusXM agreement,
§1(b)–(c)](https://www.sec.gov/Archives/edgar/data/908937/000110465926124177/tm2629270d1_ex10-2.htm)
distinguishes an end-of-term change of CEO from the continuation of
vested options, forfeiture of certain unvested awards and later
certification for certain completed performance periods. The agreement
illustrates distinct event types, not a sovereign-ownership precedent
or an estimate of the rates above. Separately, recovery of already paid
compensation is not unvested-award forfeiture. For estimating the joint
distribution, link the policy arm or comparison cohort, title class,
exit or removal date, disposition, amount lost, economic effective date,
and last observation date at the individual claim level. Retain no-loss
and right-censored cases separately; a pending decision is not a zero.
Record notice, certification, effective loss, and payment dates
separately. If certification merely documents an earlier economic
loss, discount the earlier loss rather than the reporting lag.

The one-unit face value, probabilities, delay and request-only loss
are all synthetic. A symmetric comparison should account for possible
losses under both actions and justify its valuation assumptions. This is not
a new regime comparison or evidence for or against Yarvin's thesis.

```sh
python -m validation.claim_loss_timing.assay
python -m unittest discover -s tests -p test_claim_loss_timing.py -v
```
