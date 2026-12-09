# Freeze the claims test, not a calendar interpretation

Parent `2390fb1e8387737432c17bb2507d53174ca0072e`. Run508
compares routes and assumes an authorized ordinary billing claim.
Run505 showed cash receipt and claim posting are not the same.
This run makes the authorization for an amended amount explicit.

- Hold one eligible tenant and owner, same address, normal billing
  arrangement, positive number of assessed whole billing periods,
  and a recognized HAP-only change. Assume the host paid the owner
  at the changed amount throughout. Report actually cleared,
  independently attributed origin-to-host HAP cash before future
  offsets. No admin fee, initial billing, proration, rate selection,
  credit/default, new relocation, or termination procedure.
- When a change is an increase, use the full revised amount if
  the required advice is evidenced by day 10. For confirmed late
  notice, use the old rate for independently linked old-rate periods,
  and the new rate for the remaining periods. Neither the notice
  send date nor the count of business days computes the period
  linkage here. When timing or linkage is missing, keep all
  hypothetical old-period counts from 0 to the horizon; do not
  turn unobserved evidence into lateness or a point claim.
- For an accepted decrease in the simplified reviewed ledger,
  retain revised amounts from the change. Excess cleared funds
  are eligible for a prospective offset, not a cash refund that
  has already happened. For unchanged amounts the clock has no
  effect.
- Freeze four $100 baseline periods, $400 cleared cash. Increase
  to $120: day 10 authorizes $480; day 45 and an independently
  evidenced two-period old-rate prefix authorize $440. No timing
  or period linkage gives the set $400, $420, $440, $460, $480.
  Owner payment still $480. Decrease to $80: revised $320
  independent of the reported notice day, with $80 offset. Neutral
  $100 baseline and a cash-control keeping authorization fixed
  are required. The day/prefix examples are not derived from
  real calendars; the late example's business-day value labels
  an abstract late notice, not the cause of the two-period prefix.
- Check direction, boundary, exact jointly plausible readouts and
  signed accounting identity by independent whole-period postings.
  Pin the federal notice and HACC adopted plan snapshot publicly
  crosschecking the rule, not live joined data. Lean claims only
  synthetic authority/offset arithmetic. Report no regime,
  migration, data calibration, or legal date advice.
