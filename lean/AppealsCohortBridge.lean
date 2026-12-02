import Std
namespace AppealsCohortBridge

/-- Sharp bounds on new filings absent from closing stock. Opening and filed
are disjoint in this accounting model; no further entries or revisions. -/
theorem absent_iff (opening filed closing absent : Nat) :
    (∃ prior current : Nat, prior ≤ opening ∧ current ≤ filed ∧
      prior + current = closing ∧ absent + current = filed) ↔
      absent ≤ filed ∧ filed ≤ closing + absent ∧ closing + absent ≤ opening + filed := by
  constructor
  · rintro ⟨prior, current, hp, hc, hs, ha⟩
    omega
  · rintro ⟨ha, hl, hu⟩
    refine ⟨closing - (filed - absent), filed - absent, ?_⟩
    omega

theorem cohort_balance (opening filed closing prior current : Nat)
    (hp : prior ≤ opening) (hc : current ≤ filed) (hs : prior + current = closing) :
    (opening - prior) + (filed - current) = opening + filed - closing := by
  omega

/-- The aggregate residual gap is a signed bridge, not linked resolutions. -/
theorem vintage_bridge (o f c b r w d p : Int) :
    (o + f - c) - d = (o - b) + (f - r) - (c - p) -
        (w - b - r) - (p - w + d) := by omega

end AppealsCohortBridge
