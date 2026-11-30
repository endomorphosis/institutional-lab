import CivilDocketOrder

open CivilDocketOrder

-- Compare adverse ends of the rounding intervals for the two observations.
example : 2 * (93 : Int) + 1 < 2 * 136 - 1 ∧ 2 * (176 : Int) + 1 < 2 * 423 - 1 := by decide
example : consistent 91 183 ∧ consistent 92 183 := by exact one_unit_order_can_tie 91
