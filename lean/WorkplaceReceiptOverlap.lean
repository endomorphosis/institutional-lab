import Std

namespace WorkplaceReceiptOverlap

-- All members start with both home and work at the focal jurisdiction.
-- nonnegative overlap cells are the only feasibility constraints.
def feasible (n h w k : Int) : Prop :=
  0 ≤ k ∧ 0 ≤ h-k ∧ 0 ≤ w-k ∧ 0 ≤ n-h-w+k

def opening (n r s c : Int) : Int := n * (r+s-c)

def closing (n h w k r s c : Int) : Int :=
  (n-h-w+k) * (r+s-c) + (h-k)*s + (w-k)*r

def loss (h w k r s c : Int) : Int := h*r + w*s - (h+w-k)*c

theorem overlap_iff (n h w k : Int) :
    feasible n h w k ↔ max 0 (h+w-n) ≤ k ∧ k ≤ min h w := by
  unfold feasible
  simp only [Int.max_le, Int.le_min]
  omega

theorem loss_identity (n h w k r s c : Int) :
    opening n r s c - closing n h w k r s c = loss h w k r s c := by
  simp only [opening, closing, loss, Int.mul_add, Int.mul_sub, Int.add_mul, Int.sub_mul]
  omega

theorem loss_mono (h w k l r s c : Int) (overlap : k ≤ l) (credit : 0 ≤ c) :
    loss h w k r s c ≤ loss h w l r s c := by
  have hm : h+w-l ≤ h+w-k := by omega
  have p := Int.mul_le_mul_of_nonneg_right hm credit
  unfold loss
  omega

theorem sharp_endpoints (n h w r s c : Int)
    (hh : 0 ≤ h ∧ h ≤ n) (hw : 0 ≤ w ∧ w ≤ n) (credit : 0 ≤ c) :
    let lo := max 0 (h+w-n)
    let hi := min h w
    feasible n h w lo ∧ feasible n h w hi ∧
      ∀ k, feasible n h w k →
        loss h w lo r s c ≤ loss h w k r s c ∧ loss h w k r s c ≤ loss h w hi r s c := by
  dsimp
  have bounds : max 0 (h+w-n) ≤ min h w := by
    simp only [Int.max_le, Int.le_min]
    omega
  refine ⟨(overlap_iff ..).2 ⟨Int.le_refl _, bounds⟩,
    (overlap_iff ..).2 ⟨bounds, Int.le_refl _⟩, ?_⟩
  intro k hk
  have ⟨lo, hi⟩ := (overlap_iff ..).1 hk
  exact ⟨loss_mono h w _ _ r s c lo credit, loss_mono h w _ _ r s c hi credit⟩

theorem no_credit_invariance (h w k l r s : Int) :
    loss h w k r s 0 = loss h w l r s 0 := by
  simp [loss]

theorem matched_margins_reversal :
    feasible 2 1 1 0 ∧ feasible 2 1 1 1 ∧
    0 < (2 : Int) - loss 1 1 0 4 4 4 ∧ (2 : Int) - loss 1 1 1 4 4 4 < 0 := by
  unfold feasible loss
  decide

end WorkplaceReceiptOverlap
