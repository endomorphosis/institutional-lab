import Std

namespace PortInBillingWorkload

def bounds (total lowerNew upperNew : Nat) : Nat × Nat :=
  (total - upperNew, total - lowerNew)

def canAllocate (total lowerNew upperNew recurring : Nat) : Prop :=
  ∃ fresh : Nat, lowerNew ≤ fresh ∧ fresh ≤ upperNew ∧ fresh + recurring = total

/-- Every integer minute in the returned interval has a physical allocation. -/
theorem sharp_partition (total lo hi b : Nat) (hlo : lo ≤ hi) (hhi : hi ≤ total) :
    canAllocate total lo hi b ↔ (bounds total lo hi).1 ≤ b ∧ b ≤ (bounds total lo hi).2 := by
  simp only [canAllocate, bounds]
  constructor
  · rintro ⟨n, hn₁, hn₂, hn₃⟩
    omega
  · intro ⟨h₁, h₂⟩
    refine ⟨total - b, ?_, ?_, ?_⟩ <;> omega

theorem exact_new_minutes_pin_recurring (total fresh b : Nat) (h : fresh ≤ total) :
    canAllocate total fresh fresh b ↔ b = total - fresh := by
  rw [sharp_partition total fresh fresh b (Nat.le_refl _) h]
  simp only [bounds]
  omega

def reportable (matched closed : Bool) (billed : Nat) : Bool :=
  matched && closed && decide (0 < billed)

theorem reportable_requires_all_gates (m c : Bool) (billed : Nat) :
    reportable m c billed = true ↔ m = true ∧ c = true ∧ 0 < billed := by
  simp [reportable, Bool.and_eq_true, and_assoc]

theorem no_billed_denominator_no_rate (m c : Bool) :
    reportable m c 0 = false := by simp [reportable]

theorem known_new_band_supplies_sharp_endpoints :
    bounds 310 70 240 = (70, 240) ∧
      canAllocate 310 70 240 70 ∧ canAllocate 310 70 240 240 := by
  refine ⟨rfl, ?_, ?_⟩
  · exact ⟨240, by decide, by decide, by decide⟩
  · exact ⟨70, by decide, by decide, by decide⟩

theorem same_pooled_total_distinct_billing_and_margin :
    (240 : Nat) + 35 * 2 = 310 ∧ 70 + 120 * 2 = (310 : Nat) ∧
      310 = 155 * (1 + 2 / 2 : Nat) ∧
      (3574 : Int) - 50 * 35 = 1824 ∧ (3574 : Int) - 50 * 120 = -2426 := by decide

end PortInBillingWorkload
