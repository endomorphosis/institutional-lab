import WarrantyVintage

open FoiaClosure WarrantyVintage

-- The published heading shares decrease. This is a comparison of columns.
example : (981 : Int) * 2469 < 845 * 2971 := by decide

-- With an illustrative 845 otherwise unlabeled assets of one vintage in
-- each status universe, both extremes remain possible. 845 is not an
-- observed vintage size, and the two universes need not match asset for asset.
example :
    (∃ x₂ x₃, Feasible 2469 845 845 x₂ ∧ Feasible 2971 845 981 x₃ ∧ x₂ < x₃) ∧
    (∃ x₂ x₃, Feasible 2469 845 845 x₂ ∧ Feasible 2971 845 981 x₃ ∧ x₃ < x₂) :=
  both_vintage_orders 2469 2971 845 845 981
    (by decide) (by decide) (by decide) (by decide) (by decide)

-- One extra asset in the Q2 vintage rules out full overlap there.
example : ¬ Feasible 2469 846 845 846 := by
  unfold Feasible
  decide
