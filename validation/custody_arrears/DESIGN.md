# Run447: standing arrears during split custody
Unchanged authority taxonomy and existing no-carry comparison from
validation/split_custody_payments/replay.py. Exogenous simulation ledger,
not empirical, welfare, enforcement success, or regime ranking.

Per close, add explicitly supplied exogenous cash top-up, expire all
pending claims whose deadline is strictly before the tick, post the
new scheduled whole standing claim (if nonzero), pay permitted standing
claims in declared priority, then attempt the current discretionary
request. Standing can clear when requester satisfies policy authority or
the preauthorized continuity channel is live; discretionary is always
custody-only or joint per policy and never carried. Use existing
custodian_all, joint_all, continuity_joint meanings. Capture neither
rights nor adoption. Claims are keyed by sequential due close with
inclusive deadline due+wait, wait nonnegative; all active claims are
tried, skip any individually unaffordable and proceed, not a blocking queue.
Priority oldest_first or newest_first (i.e. current first if present).
Failed claims remain until a later opening passes the deadline; last
pending is right-censored, not imputed expired. Report separate booked,
paid on-time, paid late, expired, pending, discretionary, top-up and balance.
Exact matched witnesses:
- Old three closes (office,custody,requester,s,d): (1,1,1,2,3),
  (2,1,1,2,3), (2,2,2,2,3), initial stock10 and no top-ups, channel live.
  wait=0 matches earlier cash movement; its final pending remains unknown.
  wait=1 joint oldest can clear due2 and due3 at close3; contrast with
  continuity, which paid due2 on-time, on the same initial stock.
- Scarce case initial stock8, first three same except discretionary0
  at close3; add fourth unified close (2,2,2,0,0) with cash top-up2.
  wait=1. Compare joint oldest vs newest first at close3 and close4.
  At close3, each has paid 4 total but different due IDs and on-time
  counts; at close4 one claim expires under newest vs recovers under oldest.
- Unaffordable oldest claim bypass controlled on explicitly unequal amounts.
- Controls for custody vacancy, standing channel outage, missing versus zero,
  wait=0 equivalence to the old cash ledger, cash conservation and claim
  conservation at every observed close. All model inputs named.
