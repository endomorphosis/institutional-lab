import Std.Tactic

namespace CmtoDestination

/-- Collapse a joint table into the target row versus other rows and the
    target column versus other columns. The first cell is their intersection. -/
theorem cell_bounds (cell rowRest colRest neither : Nat) :
    (cell + rowRest) + (cell + colRest) - (cell + rowRest + colRest + neither) ≤ cell ∧
    cell ≤ min (cell + rowRest) (cell + colRest) := by
  omega

theorem cmto_other_to_high_bounds (cell rowRest colRest neither : Nat)
    (hr : cell + rowRest = 714)
    (hc : cell + colRest = 532)
    (ht : cell + rowRest + colRest + neither = 1000) :
    246 ≤ cell ∧ cell ≤ 532 := by
  have h := cell_bounds cell rowRest colRest neither
  rw [ht, hr, hc] at h
  exact h

/-- Row and column totals for a 3 × 3 coupling in high, other, none order. -/
def CouplingMatches (hh ho hn oh oo on nh no nn : Nat) : Prop :=
  hh + ho + hn = 154 ∧ oh + oo + on = 714 ∧ nh + no + nn = 132 ∧
  hh + oh + nh = 532 ∧ ho + oo + no = 341 ∧ hn + on + nn = 127

theorem lower_witness : CouplingMatches 154 0 0 246 341 127 132 0 0 := by unfold CouplingMatches; decide
theorem upper_witness : CouplingMatches 0 154 0 532 182 0 0 5 127 := by unfold CouplingMatches; decide

end CmtoDestination
