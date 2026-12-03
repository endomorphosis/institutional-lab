import Std

/-!
A hypothetical additive weight ledger with exactly one unresolved milestone.
It is not an encoding of any agency's rules for reductions or payments.
-/
namespace MilestoneWeightIdentification

def positiveWeights (ws : List Nat) : Prop :=
  ∀ w ∈ ws, 0 < w

private theorem count_le_sum (ws : List Nat) (h : positiveWeights ws) :
    ws.length ≤ ws.sum := by
  induction ws with
  | nil => simp
  | cons w rest ih =>
    have hw := h w (by simp)
    have hr : positiveWeights rest := by
      intro v hv
      exact h v (by simp [hv])
    have hs := ih hr
    simp only [List.length_cons, List.sum_cons]
    omega

private theorem sum_ones (k : Nat) : (List.replicate k (1 : Nat)).sum = k := by
  induction k with
  | zero => rfl
  | succ k h =>
    simp [List.replicate_succ, h, Nat.add_comm]

/-- Given k+1 passing milestones and one unresolved milestone, a known
    total and positive integer weights alone identify only this interval.
    The witness puts spare passing weight on one passing milestone. -/
theorem unresolved_weight_interval (k total unresolved : Nat) :
    (0 < unresolved ∧ ∃ passing : List Nat,
      passing.length = k + 1 ∧ positiveWeights passing ∧
      passing.sum + unresolved = total) ↔
    0 < unresolved ∧ unresolved + (k + 1) ≤ total := by
  constructor
  · rintro ⟨hu, ws, hl, hp, ht⟩
    have hlow := count_le_sum ws hp
    exact ⟨hu, by omega⟩
  · rintro ⟨hu, hb⟩
    have hr : 0 < total - unresolved - k := by omega
    refine ⟨hu, (total - unresolved - k) :: List.replicate k 1, ?_, ?_, ?_⟩
    · simp
    · intro w hw
      simp only [List.mem_cons, List.mem_replicate] at hw
      rcases hw with rfl | ⟨_, rfl⟩
      · exact hr
      · decide
    · simp only [List.sum_cons, sum_ones]
      omega

end MilestoneWeightIdentification
