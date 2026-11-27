import Std

namespace ReciprocalCorroboration

/-- Four conditional contingency cells in common integer units, with marginal
    counts a and b and joint count j in a stratum of size n. -/
def Feasible (n a b j : Int) : Prop :=
  0 ≤ j ∧ 0 ≤ a - j ∧ 0 ≤ b - j ∧ 0 ≤ n - a - b + j

theorem feasible_iff (n a b j : Int) :
    Feasible n a b j ↔ max 0 (a + b - n) ≤ j ∧ j ≤ min a b := by
  unfold Feasible
  omega

theorem lower_attained (n a b : Int) (ha : 0 ≤ a ∧ a ≤ n) (hb : 0 ≤ b ∧ b ≤ n) :
    Feasible n a b (max 0 (a + b - n)) := by
  rw [feasible_iff]
  omega

theorem upper_attained (n a b : Int) (ha : 0 ≤ a ∧ a ≤ n) (hb : 0 ≤ b ∧ b ≤ n) :
    Feasible n a b (min a b) := by
  rw [feasible_iff]
  omega

/-- Run227's immediate-cutoff sign score at half discount. The scale n is
not necessarily an observed sample size. Both true-action strata use it. -/
def score (n f s : Int) : Int := 2*s - n - 3*f

theorem robust_honor_iff (n a b c d : Int)
    (ha : 0 ≤ a ∧ a ≤ n) (hb : 0 ≤ b ∧ b ≤ n)
    (hc : 0 ≤ c ∧ c ≤ n) (hd : 0 ≤ d ∧ d ≤ n) :
    (∀ f s, Feasible n a b f → Feasible n c d s → 0 < score n f s) ↔
      0 < score n (min a b) (max 0 (c + d - n)) := by
  constructor
  · intro all
    exact all _ _ (upper_attained n a b ha hb) (lower_attained n c d hc hd)
  · intro bound f s hf hs
    rw [feasible_iff] at hf hs
    unfold score at *
    omega

theorem possible_honor_iff (n a b c d : Int)
    (ha : 0 ≤ a ∧ a ≤ n) (hb : 0 ≤ b ∧ b ≤ n)
    (hc : 0 ≤ c ∧ c ≤ n) (hd : 0 ≤ d ∧ d ≤ n) :
    (∃ f s, Feasible n a b f ∧ Feasible n c d s ∧ 0 < score n f s) ↔
      0 < score n (max 0 (a + b - n)) (min c d) := by
  constructor
  · rintro ⟨f, s, hf, hs, gain⟩
    rw [feasible_iff] at hf hs
    unfold score at *
    omega
  · intro bound
    exact ⟨_, _, lower_attained n a b ha hb, upper_attained n c d hc hd, bound⟩

end ReciprocalCorroboration
