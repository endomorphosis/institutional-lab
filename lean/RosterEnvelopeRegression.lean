import RosterEnvelope
open RosterEnvelope

-- Three known residents, one optional, known event count in [1,2].
-- Lower endpoint completed with no optional events; upper with an optional event.
example : 1 * (3+1) ≤ (1+0) * (3+1) ∧ (1+0) * (3+1) ≤ (2+1) * (3+1) := by decide
example : 1 * (3+1) ≤ (2+1) * (3+1) ∧ (2+1) * (3+1) ≤ (2+1) * (3+1) := by decide
-- Optional nonmembership changes the denominator, not just the event count.
example : 1 * (3+0) ≤ (2+0) * (3+1) ∧ (2+0) * (3+1) ≤ (2+1) * (3+0) := by decide
-- Algebra holds at zero, but does not assert that 0/0 is a share.
example : 0 * (0+0) ≤ (0+0) * (0+0) ∧ (0+0) * (0+0) ≤ (0+0) * (0+0) := by decide
-- The h <= n premise is necessary: h=2, n=1 makes endpoint monotonicity false.
example : ¬ ((2+0)*(1+1) ≤ (2+1)*(1+0)) := by decide
example (n u m : Nat) (hm : m ≤ u) (hn : 0 < n+m) : 0 < n+u :=
  maximum_denominator_positive n u m hm hn
