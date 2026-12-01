import CopperRecyclingFlow

open CopperRecyclingFlow

example : Valid 100 40 40 :=
  (partition_iff 100 40 40).2 ⟨60, 0, by decide, by decide⟩

example : Valid 100 80 40 :=
  (partition_iff 100 80 40).2 ⟨20, 40, by decide, by decide⟩

example : ¬ Valid 100 39 40 := by
  intro h
  exact (by decide : ¬ (40 : Nat) ≤ 39) h.1

example : Valid 100 100 100 := ⟨by decide, by decide⟩
