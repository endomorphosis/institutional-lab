import Std
set_option autoImplicit false

namespace ParcoursupAidTiming

-- Minimum and maximum members of one group in a fixed-size prefix.
def lo (total g e : Int) : Int := max 0 (e-(total-g))
def hi (g e : Int) : Int := min g e

theorem member_bounds (total g e x : Int)
    (hx : 0 ≤ x ∧ x ≤ g ∧ 0 ≤ e-x ∧ e-x ≤ total-g) :
    lo total g e ≤ x ∧ x ≤ hi g e := by
  simp only [lo, hi]
  omega

-- Either ordered witness fills the first group, then the third/other
-- group, then the last group. Middle usage is the remaining early mass.
theorem ordered_witness (first other last e : Int)
    (h : 0 ≤ first ∧ 0 ≤ other ∧ 0 ≤ last ∧ 0 ≤ e ∧ e ≤ first+other+last) :
    let a := hi first e
    let c := lo (first+other+last) last e
    let b := e-a-c
    0 ≤ a ∧ a ≤ first ∧ 0 ≤ b ∧ b ≤ other ∧ 0 ≤ c ∧ c ≤ last := by
  simp only [lo, hi]
  omega

theorem ordered_prefix_nested (first other last e₁ e₂ : Int)
    (h : 0 ≤ first ∧ 0 ≤ other ∧ 0 ≤ last ∧ 0 ≤ e₁ ∧ e₁ ≤ e₂ ∧ e₂ ≤ first+other+last) :
    let total := first+other+last
    hi first e₁ ≤ hi first e₂ ∧ lo total last e₁ ≤ lo total last e₂ ∧
    e₁-hi first e₁-lo total last e₁ ≤ e₂-hi first e₂-lo total last e₂ := by
  simp only [lo, hi]
  omega

-- The risk difference numerator with positive denominator bTot*nTot.
def score (bTot nTot b n : Int) : Int := b*nTot-n*bTot

theorem score_order (bTot nTot b₁ b₂ n₁ n₂ : Int)
    (hb : 0 ≤ bTot) (hn : 0 ≤ nTot) (hB : b₁ ≤ b₂) (hN : n₂ ≤ n₁) :
    score bTot nTot b₁ n₁ ≤ score bTot nTot b₂ n₂ := by
  have p := Int.mul_le_mul_of_nonneg_right hB hn
  have q := Int.mul_le_mul_of_nonneg_right hN hb
  simp only [score]
  omega

-- Full within-formation support and an interior timing margin allow a
-- positive gap by filling B first. Swapping B and N admits a negative gap.
theorem first_group_strictly_ahead (first other last e : Int)
    (h : 0 < first ∧ 0 ≤ other ∧ 0 < last ∧ 0 < e ∧ e < first+other+last) :
    0 < score first last (hi first e) (lo (first+other+last) last e) := by
  rcases h with ⟨hf, ho, hl, he, ht⟩
  by_cases hh : e ≤ first
  · have hiEq : hi first e = e := by simp only [hi]; omega
    have loEq : lo (first+other+last) last e = 0 := by
      simp only [lo]
      omega
    rw [hiEq, loEq]
    simpa [score] using Int.mul_pos he hl
  · have hiEq : hi first e = first := by simp only [hi]; omega
    have lt : 0 < last - lo (first+other+last) last e := by
      simp only [lo]
      omega
    rw [hiEq]
    unfold score
    rw [Int.mul_comm (lo (first+other+last) last e) first, ← Int.mul_sub]
    exact Int.mul_pos hf lt

theorem last_group_strictly_behind (first other last e : Int)
    (h : 0 < first ∧ 0 ≤ other ∧ 0 < last ∧ 0 < e ∧ e < first+other+last) :
    score last first (lo (first+other+last) last e) (hi first e) < 0 := by
  have pos := first_group_strictly_ahead first other last e h
  simp only [score] at pos ⊢
  omega

end ParcoursupAidTiming
