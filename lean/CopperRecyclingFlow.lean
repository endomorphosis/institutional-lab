import Std.Tactic

namespace CopperRecyclingFlow

/-- A closed retired cohort with all collected material processed once. -/
def Valid (retired collected returned : Nat) : Prop :=
  returned ≤ collected ∧ collected ≤ retired

/-- Exactly the in-range collection counts have a two-stage partition
    consistent with fixed retired and returned quantities. -/
theorem partition_iff (retired collected returned : Nat) :
    Valid retired collected returned ↔
      ∃ missed residue : Nat, retired = collected + missed ∧ collected = returned + residue := by
  constructor
  · intro ⟨hr, hc⟩
    exact ⟨retired - collected, collected - returned, by omega, by omega⟩
  · rintro ⟨missed, residue, ht, hc⟩
    exact ⟨by omega, by omega⟩

/-- At fixed retired and returned masses, reassigning losses between
    stages cannot change total missing material. -/
theorem aggregate_missing (retired collected returned : Nat)
    (h : Valid retired collected returned) :
    (retired - collected) + (collected - returned) = retired - returned := by
  obtain ⟨hr, hc⟩ := h
  omega

/-- No decoder of collection from just retired and returned mass works
    for every valid ledger, even with positive throughput and return. -/
theorem aggregate_output_not_identifying :
    ¬ ∃ decode : Nat → Nat → Nat, ∀ retired collected returned : Nat,
      0 < returned → Valid retired collected returned → decode retired returned = collected := by
  rintro ⟨decode, h⟩
  have low := h 100 40 40 (by decide) ⟨by decide, by decide⟩
  have high := h 100 80 40 (by decide) ⟨by decide, by decide⟩
  omega

end CopperRecyclingFlow
