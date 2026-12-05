import Std

/-! Bookkeeping for destination-specific published numbers and recorded allocations. -/
namespace AdmissionNumberAccounting

structure Row where
  target : Nat
  allocated : Nat

def total (f : Row → Nat) (rows : List Row) : Nat := (rows.map f).sum
def remaining (r : Row) : Nat := r.target - r.allocated
def excess (r : Row) : Nat := r.allocated - r.target
def minimumCap (r : Row) : Nat := r.target + excess r

theorem local_balance (r : Row) :
    r.target + excess r = r.allocated + remaining r := by
  simp only [excess, remaining]
  omega

theorem aggregate_balance (rows : List Row) :
    total Row.target rows + total excess rows =
      total Row.allocated rows + total remaining rows := by
  induction rows with
  | nil => simp [total]
  | cons r rs ih =>
    simp only [total, List.map_cons, List.sum_cons] at ih ⊢
    have h := local_balance r
    omega

theorem pooled_excess_le_local (rows : List Row) :
    total Row.allocated rows - total Row.target rows ≤ total excess rows := by
  have h := aggregate_balance rows
  omega

theorem minimum_cap_characterization (r : Row) (cap : Nat) :
    minimumCap r ≤ cap ↔ r.target ≤ cap ∧ r.allocated ≤ cap := by
  simp only [minimumCap, excess]
  omega

theorem minimum_total_cap (rows : List Row) (cap : Row → Nat)
    (h : ∀ r ∈ rows, r.target ≤ cap r ∧ r.allocated ≤ cap r) :
    total minimumCap rows ≤ total cap rows := by
  induction rows with
  | nil => simp [total]
  | cons r rs ih =>
    have hr := (minimum_cap_characterization r (cap r)).mpr (h r (by simp))
    have hs := ih (fun a ha => h a (by simp [ha]))
    simp only [total, List.map_cons, List.sum_cons] at hs ⊢
    omega

end AdmissionNumberAccounting
