import Std

/-! Accounting bounds under an explicit same-cohort, no-double-count cap.
Amounts are integers on one declared reporting grid. Neither agency outlays
nor any hypothetical onward amounts are observations of final settlement. -/
namespace BankPassThrough

def HitsHalf (obligations bankOnward otherOnward : Int) : Prop :=
  obligations ≤ 2 * (bankOnward + otherOnward)

/-- Some allowed value for other onward payments clears the threshold exactly
    when their upper bound suffices. The endpoint supplies a witness. -/
theorem possible_half_iff (obligations bankOnward otherCap : Int)
    (hcap : 0 ≤ otherCap) :
    (∃ y : Int, 0 ≤ y ∧ y ≤ otherCap ∧ HitsHalf obligations bankOnward y) ↔
      HitsHalf obligations bankOnward otherCap := by
  unfold HitsHalf
  constructor
  · rintro ⟨y, _, hy, hh⟩
    omega
  · intro h
    exact ⟨otherCap, hcap, (by omega), h⟩

/-- Guaranteeing the threshold for every allowed other onward payment means
    it must hold even with none. -/
theorem guaranteed_half_iff (obligations bankOnward otherCap : Int)
    (hcap : 0 ≤ otherCap) :
    (∀ y : Int, 0 ≤ y → y ≤ otherCap → HitsHalf obligations bankOnward y) ↔
      HitsHalf obligations bankOnward 0 := by
  unfold HitsHalf
  constructor
  · intro h
    exact h 0 (by omega) hcap
  · intro h y hy _
    omega

/-- The same booked outlays allow two hypothetical downstream allocations
    when even zero and full permitted onward payment disagree on the target. -/
theorem booked_counts_do_not_identify_half (obligations bankCap otherCap : Int)
    (hb : 0 ≤ bankCap) (ho : 0 ≤ otherCap) (hp : 0 < obligations)
    (hfull : HitsHalf obligations bankCap otherCap) :
    (∃ x y : Int, 0 ≤ x ∧ x ≤ bankCap ∧ 0 ≤ y ∧ y ≤ otherCap ∧
      HitsHalf obligations x y) ∧
    (∃ x y : Int, 0 ≤ x ∧ x ≤ bankCap ∧ 0 ≤ y ∧ y ≤ otherCap ∧
      ¬ HitsHalf obligations x y) := by
  refine ⟨⟨bankCap, otherCap, hb, (by omega), ho, (by omega), hfull⟩,
    ⟨0, 0, (by omega), hb, (by omega), ho, ?_⟩⟩
  unfold HitsHalf
  omega

end BankPassThrough
