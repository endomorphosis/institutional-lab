# A returned holding deposit is not necessarily spendable before exit

**Synthetic boundary test.** A resident at A tries to rent from B, whose
unit fails a qualifying rental-assistance inspection. C makes a separate
fallback offer. B mails the full holding deposit back in both cases.
Only the date the refund becomes spendable changes. The entitlement
is neither new money nor a second household's bridge.

[Washington RCW 59.18.253(2)–(4)](https://app.leg.wa.gov/rcw/default.aspx?cite=59.18.253)
motivates the distinction between mailing and liquidity. The section
addresses a holding deposit after an offer, caps it at one quarter of
first rent, and requires prompt return after notice of qualifying
inspection failure. Properly addressed prepaid first-class mailing
is a route to compliance. We stipulate prompt mailing, do not infer
when any particular mailing is prompt, and do not assign an observed
transit or clearing time. The ten-day statutory provision about an
inspection not yet occurring is not modeled as a refund or second-offer
deadline. The [HUD search and leasing guide](https://www.hud.gov/sites/default/files/PIH/documents/HCV-Guidebook_Housing-Search-and-Leasing-Chapter_June-2025.pdf#page=19)
describes the separate voucher/tenancy-approval clock; C's cutoff is fictional.

## Exact comparison

A resident starts with 100 units; B holds 40 against first rent 160.
C requires 80 by day 12. B mails on day 9 and the refund is delivered
on day 11 in both main cases, but whether it clears before the cutoff
affects what the resident can pay. The resident wishes to move only
under extraction, and moves to C if the offer is open and affordable.
The origin's extraction gain is 3 and a lost resident costs it 5.

| Spendable day | Cash at cutoff before payment | C paid under extraction | Extraction margin |
| --- | ---: | ---: | ---: |
| 11 | 100 | 80 | −2 |
| 12, inclusive cutoff | 100 | 80 | −2 |
| 12, strict cutoff | 60 | 0 | +3 |
| 13 | 60 | 0 | +3 |

At the cutoff, 60 in cash plus the outstanding claim of 40 is
still 100 in nominal assets. When the deposit clears on day 13,
delivery on day 11 rather than day 13 doesn't change the cutoff result.
No exit is restored when the fallback isn't offered, the resident
declines, or the full wallet falls short. If both origin actions lose
the resident after clearance, the **relative** margin remains +3.

Among 720 matched settings, delaying settlement (holding postal day
fixed) changes affordability in 144, extraction-conditional exit in 48,
restraint-conditional exit in 24, and changes a strict restraint
incentive to strict extraction in six. Six more go from tie to strict
extraction. The other 708 keep the sign, including persistent ties and
persistent restraint. These are counts of design cells, not population
rates. No hidden reselection, loan, relocation maintenance or
later destination is modeled.

## Reproduce and interpret

- **Simulation:** [locked design](../validation/refund_clock/DESIGN.md),
  [model](../validation/refund_clock/assay.py), [independent receipt](../validation/refund_clock/INDEPENDENT.txt).
  This isolates an already-owned deposit returned by a *failed destination*
  regardless of relocation, not the [origin escrow rollover](DEPOSIT_ROLLOVER_EXIT.md)
  released after closing, or [someone else's departure unlocking a bridge](EXIT_GUARANTOR_CLOCK.md).
- **Lean:** [conditional accounting and thresholds](../lean/RefundClock.lean).
  Timely settlement flips affordability exactly when free cash is below
  the required payment but total initial cash is sufficient. Payoff
  reversal further requires a policy-dependent exit and, in that case,
  a positive gain smaller than the lost-resident cost. The kernel checks
  these model propositions, not proof-to-Python equivalence or tenancy law.
- **Evidence:** the statute documents a return process, not measured delay,
  take-up or lost moves. Calibration would require linked dates of
  deposit collection, inspection notice, dispatch, spendable credit,
  fallback offer expiration and realized exit, with failed/no-offer cases
  retained. There are no changed engine defaults, fitted parameters or
  regime rankings.

From the repository root:

    python3 -m validation.refund_clock.assay --output /tmp/refund-clock.jsonl
    gzip -dc validation/refund_clock/report.json.gz | cmp /tmp/refund-clock.jsonl -
    python3 validation/refund_clock/independent.py --report validation/refund_clock/report.json.gz
    python3 -m unittest discover -s empirical/tests -p test_refund_clock.py
