import CountyAGIBalance
open CountyAGIBalance

-- The published panel's 2023–24 domestic outside-only margins.
example : (45244 : Int) - 44839 = 405 := by decide
example : (3491197 : Int) - 4198112 = -706915 := by decide
example (rate : Int) (h : 0 ≤ rate) :
    (706915 : Int) ≤
      max (45244 * rate - 3491197) (3491197 - 45244 * rate) +
      max (44839 * rate - 4198112) (4198112 - 44839 * rate) := by
  have hs := equal_agi_cannot_reverse 45244 44839 rate (by decide) h
  exact wrong_sign_gross_floor 3491197 4198112 (45244 * rate) (44839 * rate) (by omega)

-- The Multnomah 2023–24 count balance changes sign when internal moves are removed.
example : (0 : Int) < -524 - ((4276 + 1865) - (4697 + 2702)) :=
  (exterior_positive_iff (-524) (4276 + 1865) (4697 + 2702)).2 (by decide)
