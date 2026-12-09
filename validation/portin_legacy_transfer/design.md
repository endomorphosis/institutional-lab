# Bounded post-transfer deadline test

Parent `767c1972f125454ddc4ae6ddc9532a56dd0d307b`. Run 505 distinguished
received, posted and attributable money. The new question is whether an
effective funding transfer and eventual legacy collection suffice to
establish liquidity by a particular post-transfer HAP deadline.

- **Source boundary:** pin the May 2019 HUD guide, pp. 27–28, §7.6. A
  permanent transfer changes units, authority and prospective billing;
  it leaves prior amounts due with the initial PHA. Separately replay
  the 2011 Sanford audit's effective program-transfer date. Do not
  apply the later guide retroactively to the audit, equate prospective
  authority with cash, invent a payment series or estimate sanction
  frequency, lag or effectiveness.
- **Closed conditional ledger:** one effective transfer, one modeled HAP
  due amount, one known opening legacy claim, and known opening cash
  available for this due amount at transfer. Only independently classified,
  nonduplicate amounts usable for that obligation, not approval or
  posting timestamps, enter the cash prefix. Typed future-funding and
  legacy-recovery receipts are disjoint. Observe through review at or
  after the due cutoff. Ignore all other competing uses, prefunding and
  intervening cash flows by restricting scope, not by zero-filling unknowns.
- **Freeze example:** transfer day 0, due day 10, review day 20; one unit,
  $100 budget authority, $100 due, $80 current funding usable before day
  10, $0 spendable opening cash, $60 opening legacy claim. Hold everything
  fixed except move one $20 legacy recovery from day 10 to day 11.
  At-day and late records have equal totals by review, but only the
  at-day collection closes the modeled funding gap by day 10. Lack of
  a matched record causes abstention, not inferred nonpayment.
- **Checks:** independently enumerate small literal cash/claim ledgers,
  verify endpoint maturity and duplicates, replay pinned sources and JSON,
  certify the integer gap identities in Lean. No claim about actual HAP
  performance, solvency or the success of any form of government.
