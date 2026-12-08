import Std.Tactic

namespace SmartcardDay14Coverage

/-- Ignorance at the boundary is distinct from an observed negative. -/
inductive Resolution where
  | timely
  | notTimely
  | unknown
  deriving DecidableEq

/-- Inputs are validated civil-day offsets, not Stata encodings. -/
def paid (interview collection : Nat) : Resolution :=
  if interview < collection then .unknown
  else if collection ≤ 14 then .timely else .notTimely

def unpaid (interview : Nat) : Resolution :=
  if 14 < interview then .notTimely else .unknown

theorem paid_day_14_is_timely (interview : Nat) (h : 14 ≤ interview) :
    paid interview 14 = .timely := by
  simp [paid, Nat.not_lt.mpr h]

theorem unpaid_needs_later_date (interview : Nat) :
    unpaid interview = .notTimely ↔ 14 < interview := by
  by_cases h : 14 < interview <;> simp [unpaid, h]

theorem future_receipt_is_unknown (interview collection : Nat)
    (h : interview < collection) : paid interview collection = .unknown := by
  simp [paid, h]

/-- At the same interview date, a later same-day payment is unresolved
    unless sub-day order or end-of-day observation is established. -/
theorem day_14_interview_asymmetry :
    paid 14 14 = .timely ∧ unpaid 14 = .unknown := by decide

/-- With a fixed roster and free binary completion, possible timely
    counts are precisely the integer interval between these endpoints. -/
theorem sharp_completion_counts (timely unknown total : Nat) :
    (∃ extra, extra ≤ unknown ∧ total = timely + extra) ↔
      timely ≤ total ∧ total ≤ timely + unknown := by
  constructor
  · rintro ⟨extra, h, rfl⟩
    omega
  · rintro ⟨lower, upper⟩
    exact ⟨total - timely, by omega, by omega⟩

end SmartcardDay14Coverage
