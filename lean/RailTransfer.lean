import Std

/-! Date partition and count arithmetic, not a causal model of the rail transfers. -/
namespace RailTransfer

def oldDays (start stop transfer : Int) : Int :=
  min (stop - start) (max 0 (transfer - start))

def newDays (start stop transfer : Int) : Int :=
  stop - start - oldDays start stop transfer

theorem days_partition (s e t : Int) (h : s ≤ e) :
    0 ≤ oldDays s e t ∧ 0 ≤ newDays s e t ∧
    oldDays s e t + newDays s e t = e - s := by
  unfold newDays oldDays
  omega

theorem transition_start_is_all_new (s e : Int) (h : s ≤ e) :
    oldDays s e s = 0 ∧ newDays s e s = e - s := by
  unfold newDays oldDays
  omega

theorem next_day_transfer_splits (s e : Int) (h : s + 1 ≤ e) :
    oldDays s e (s + 1) = 1 ∧ newDays s e (s + 1) = e - s - 1 := by
  unfold newDays oldDays
  omega

theorem half_weight_between_alternatives (f p : Int) (hp : 0 ≤ p) :
    2 * f ≤ 2 * f + p ∧ 2 * f + p ≤ 2 * (f + p) := by
  omega

theorem greater_anglia_count_delta :
    (622 : Int) * 34346 - 586 * 34386 = 1213016 ∧
    (349 : Int) * 34346 - 424 * 34386 = -2592910 := by decide

def gaCrossMult (wNum wDen : Int) : Int := 606508 * wDen - 1296455 * wNum

theorem ga_sign_boundary (n d : Int) :
    0 < gaCrossMult n d ↔ 1296455 * n < 606508 * d := by
  unfold gaCrossMult
  omega

theorem ga_tie_boundary : gaCrossMult 606508 1296455 = 0 := by decide

theorem partial_period_count_bounds (startNew partialAll inside : Int)
    (lo : 0 ≤ inside) (hi : inside ≤ partialAll) :
    startNew ≤ startNew + inside ∧ startNew + inside ≤ startNew + partialAll := by
  omega

end RailTransfer
