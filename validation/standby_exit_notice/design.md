# Standby admission and the outside-option clock: prospective design

Run 498. Parent: `d58601b127ecde1c20dc8d53eae3abdeb3b6ccdf`.
This declaration was staged in the working copy before the experiment was
computed. All physical slots, utilities, odds, gains and losses are synthetic.
No calibration, empirical observation or world-simulator run is planned.

- Origin A chooses extraction or restraint before readiness. Only under
  extraction do X and Y want to move, conditional on being ready. X can
  use B only; Y can use B or C. Each destination has one seat. X always
  has priority at B. There is no charge, private transfer or replacement
  decision after admissions; readiness is exogenous.
- Availability/control: in both arms X attempts B if ready, and Y may
  choose C directly if ready, preserving the outside option. In the
  exclusive arm Y cannot use B. In the standby arm Y, knowing only own
  readiness and the joint law, may instead await B. To isolate the
  single-live-option rule, Y cannot accept C while in standby. If X is
  unready, standby Y joins B. If X is ready, standby Y can use C only
  if B's denial reaches Y by C's inclusive deadline. A separate
  unavailable-C control removes C in both arms. Positive indifference
  is reported as both best responses; keep zero ties with staying too.
- Exact joint readiness `pX,pY in {1/4,1/2,3/4,1}`, overlap lower
  Fréchet, independent or upper Fréchet, deduplicated within each pair
  while retaining all generating labels. Keep degenerate readiness
  and never use the unconditional X rate for Y's decision. Compare
  probability-weighted choice scores without division by pY. Earliest
  and exact deadline inclusive are one mathematical case; freeze
  notice ticks 0/1/2 and C cutoff 1. Utility of B to Y is 10, of C is 4.
- Four owner ledgers `(gain,X→B,Y→B,Y→C)`:
  `(6,4,6,6)`, `(6,4,-6,6)`, `(6,4,6,-6)`, `(6,4,0,0)`.
  Positive margin favors extraction, negative restraint, zero tie.
  No utility is counted as owner loss by inference. The exclusive
  and each best-response standby counterfactual use identical joint
  tapes, C availability and ledger. Count B utilization, physical
  exits, exits by resident and route, Y utility and owner margin.
- Retain every parameter row and both continuations on ties. Compare
  deltas conditional on extraction only. Report a worked row at
  pX=1/2,pY=1 with all ledgers, all notices and both C availability
  conditions. Explicit negative controls: early protection, always
  coincident readiness, unavailable C and zero Y-owner loss.
- Python enumerates the four readiness states exactly and exposes
  results. Lean arithmetic targets: ledger identities, conditional
  tradeoff, inclusive cutoff, and opposite signs in the declared
  integer-ticket witness only. A second implementation independently
  checks every declared row and both arms. Separate reports count
  parameter rows and paired continuations; neither is a frequency in
  the world. The primary metric is total completed exits, not issued
  offers or reported willingness.
