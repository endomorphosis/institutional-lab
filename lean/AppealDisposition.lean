import Lean

namespace AppealDisposition

theorem approval_carry_forward (retained declined withdrawn other notAppealed incoming : Int) :
    (notAppealed + retained + incoming) -
      (notAppealed + retained + declined + withdrawn + other) =
    (incoming - declined) - (withdrawn + other) := by
  omega

theorem gross_at_least_signed (down up : Int) (hd : 0 ≤ down) (hu : 0 ≤ up) :
    up - down ≤ up + down ∧ down - up ≤ up + down := by
  omega

theorem same_net_different_gross (down up k : Int) :
    (up+k)-(down+k) = up-down ∧ (up+k)+(down+k) = up+down+2*k := by
  omega

/-- This predicate means the left fraction is lower with positive counts as denominators. -/
def rateLess (a n b m : Nat) : Prop := a*m < b*n

theorem opposite_rate_order_changes :
    rateLess 390 2238 305 1368 ∧ rateLess 305 23871 390 5633 := by unfold rateLess; decide

theorem opposite_rate_order_robust (u : Nat) (lo : 295 ≤ u) (hi : u ≤ 307) :
    rateLess 390 2238 u 1368 ∧ rateLess u 23871 390 5633 := by
  unfold rateLess
  omega

end AppealDisposition
