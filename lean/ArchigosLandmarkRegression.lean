import ArchigosLandmark

open ArchigosLandmark

example : atRisk 239 192 = 431 := by decide
example : starts 221 239 192 = 652 := by decide
example : starts 221 239 192 - 239 = 413 := by decide
example : 192 * starts 221 239 192 < (221 + 192) * atRisk 239 192 := by decide
example : ¬ (192 * starts 0 239 192 < (0 + 192) * atRisk 239 192) := by decide
example : ¬ (192 * starts 221 0 192 < (221 + 192) * atRisk 0 192) := by decide
example : (-5 : Int) * (2 + 3) ≤ (-5 + 3 * (-2)) * 2 := by
  exact (optional_direction (-5) (-2) 2 3 (by decide)).2 (by decide)
example : ¬ ((-5 : Int) * (2 + 3) ≤ (-5 + 3 * (-3)) * 2) := by
  intro h
  have bad := (optional_direction (-5) (-3) 2 3 (by decide)).1 h
  omega
