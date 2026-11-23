# Did the issuer actually pay a person who moved?

[The phase-scoped route audit](NATIVE_ROUTE_LEDGER.md) shows that moving
does not transfer or strip a claim title. This follow-up asks a separate
question: does a later cash settlement actually credit the same person
from the same issuing jurisdiction's bank?

The observer takes the live claim book **after** succession and measures
residence at settlement, before the current tick's migration. A departed
holder must have held that same issuer/slot at a strictly earlier
issuer-to-other-site move and still hold it away from the issuer. A
return ends that episode; an additional move between other sites does
not. We count repeated **slot-settlement observations**, not distinct
people or legal entitlements. An independent reconstruction uses the
authorized cash less actual stipend, diversion, and rebate transactions
and the least common denominator of the title fractions. Every positive
amount must match an exact journal credit with issuer, recipient, and
slot; escrow deposits are separate and not personal receipts. Smaller
balances are retained as uncommitted cash, not credited as arrears.
Neither net holdings nor escrow releases count as a cash dividend.

The baseline reproduces the pinned open-exit, audit-off native routes
(504 person crossings), food costs, survivors, opening digest, and
endpoint RNG. A further sensitivity varies the per-issuer cash limit,
holding the panel design and all other settings fixed. Each row covers
16 arms and seven settlement ticks.

| Cash limit | Away holder slot observations | Paying observations (food units) | Cash below one block | Governance unfunded |
|---:|---:|---:|---:|---:|
| 4 (baseline) | 707 | 0 (0) | 607 | 100 |
| 5 | 710 | 472 (472) | 110 | 128 |
| 8 | 701 | 485 (485) | 112 | 104 |

At limit 4, **residents received no dividends either** across 634
resident slot observations. So the baseline's zero payments do not
establish a nonresident ban. At limit 5, in the abundant seed-520
control, person 0 moved from site 0 to site 2 on tick 1. On tick 2,
`bank:0` actually credited `person:0` one food unit for slot 0.
The higher-limit arms can change later moves and survival; these
totals are not a fixed-population estimate of the cap's effect.

The first-round abundant seed-520 pair at limit 5 isolates a threshold:
same opening state, both pay a 1-unit stipend, and the control spends
4 more on four equal claims. The requested 1-unit diversion leaves 3
below the four-unit threshold, so the alternate arm pays zero dividends
and retains the 3. The executive gets one extra unit, but claimholders
lose access to four **current** units. Lean proves that at least one
representable block remains iff authorized cash covers prior spending
plus the block; the proof does not certify the Python engine or a
real-world effect.

This is an in-panel result, not evidence about another country or a
person who leaves all modeled sites. The
[household boundary ledger](HOUSEHOLD_BOUNDARY_LEDGER.md) deliberately
does not invent outside payouts. A later experiment should vary both
payout access and the priority/block funding rule, since waiving a
residence restriction alone does not fund a settlement.

```sh
python -m validation.native_claim_receipts.assay
python -m unittest discover -s empirical/tests -p test_native_claim_receipts.py -v
```

The [native service frontier](NATIVE_SERVICE_FRONTIER.md) uses fixed
post-tax budget states to check when protecting a block could displace
a hypothetical useful service rather than native diversion.
