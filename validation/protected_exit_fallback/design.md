# Prospective design: Protecting a standby applicant's fallback

Parent: `c1ed94205486ca052b832426046025563f6471a7` (late standby notice).
Compare fixed capacity, not creating another seat. Run 451 displaced a
lower-priority applicant at the standby applicant's immediate option;
here protected fallback interacts with standby priority at a separate
destination. The C-only resident exposes cross-destination displacement.

* X, Y and Z start in A. X always has priority for the only B seat
  and cannot use C. Z is always ready and can use only C. Y can use one
  seat, ranks B (10) above C (4) above staying (0), and knows their own
  readiness but not X's at application. X uses B whenever ready.
* First, if Y is ready, Y can stay or confirm C directly, claiming its
  one seat ahead of Z. Both standby arms additionally allow Y to apply
  for B without confirming C. In the unprotected arm, Z can take C
  immediately unless Y takes it directly. In the protected arm, opting
  into standby reserves C for Y; if B denies Y, Y takes that C seat
  even if B's denial is late. If B has a vacancy at tick 1, Y takes B
  and releases C then; Z is reoffered C after the specified lag and
  completes only if the reoffer arrives by tick 1, inclusive. There
  is no second window. The reservation is costless and the program
  enforces one final move per person. When Y does not exercise a
  priority claim, Z gets C at tick 0.
* At application a ready Y maximizes expected utility, keeping all
  ties. Record unreachable choices too when Y readiness mass is zero;
  they have identical outcomes. Unready X or Y cannot move.
* Enumerate all 35 joint laws on four equally weighted tapes with
  outcomes (neither ready, only X, only Y, both). Run lag 0 and 1
  at the same inclusive deadline. Compare the three arms everywhere.
  Report all choices in each arm, followed by every best-choice cross
  product for protected vs unprotected and protected vs exclusive.
* Pre-extraction gain is 41/4 or 45/4, owner losses are X-to-B 4,
  Y-to-C 6, Y-to-B either 6 or -6, Z-to-C either 5 or -5. Compare
  holding each entire ledger fixed; no departure under restraint.
  Report owner ties, signed margins and strict reversals, not a count
  of how often real owners would exercise their discretion.
* Primary example: 2 only-Y and 2 both tickets, gain 41/4, positive
  losses. Need auditable early/late routes and a genuine reoffer next
  claimant, not fractional reservation capacity. Check the same
  physical example under negative Z loss, a no-competition-in-B
  control, and tie/zero-readiness controls. Spot-check exit counts
  and resident Y's utility separately.
* Independent review: replay every route with a separate allocator
  and compare all expected counts, selected choices and owner margins.
  Lean should cover inclusive arrival, conditional ticket-count
  identities and the worked sign crossing. It does not show refinement
  or test real populations. No data fit, welfare or regime ranking,
  changes to defaults, or new society-world runs.
