import CivilDocketBurden

-- Even the least favorable rounded-band endpoints certify a lower share.
example (bTotal aTotal : Nat) (hb : bTotal ≤ 413818) (ha : 470698 ≤ aTotal) :
    124240 * bTotal < 122752 * aTotal :=
  CivilDocketBurden.ordered_shares 122752 124240 413818 470698 bTotal aTotal hb ha (by decide)

-- Closed band permits an exact boundary tie.
example : 1 ≤ (16 : Nat) ∧ (2 * 63 - 1) * 16 = 2000 * 1 ∧
    2000 * 1 ≤ (2 * 63 + 1) * 16 := by decide
