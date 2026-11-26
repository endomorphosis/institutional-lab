import UnequalRouteMargins

open IntegerRouteCirculation UnequalRouteMargins

def actual : Routes := ⟨16765, 10369, 15339, 12212, 17871, 24625⟩

example : gross actual = 97181 ∧ score actual = 2769 ∧
    netA actual = 13150 ∧ netB actual = -3269 := by decide

example : ∃ r : Routes, nonnegative r ∧ fits r 15356002 1667604 3104690 ∧
    netA r = 13150 ∧ netB r = -3269 ∧ gross r = 97181 ∧ score r = -97179 := by
  apply (exact_support 13150 (-3269) 97181 (-97179) 15356002 1667604 3104690
    (by decide) (by decide) (by decide)).2
  exact ⟨-26920, 1, by decide, by decide, by decide⟩

example : ∃ r : Routes, nonnegative r ∧ fits r 15356002 1667604 3104690 ∧
    netA r = 13150 ∧ netB r = -3269 ∧ gross r = 97181 ∧ score r = 97179 := by
  apply (exact_support 13150 (-3269) 97181 97179 15356002 1667604 3104690
    (by decide) (by decide) (by decide)).2
  exact ⟨37866, 1, by decide, by decide, by decide⟩

example (r : Routes) (hn : nonnegative r) (ha : netA r = 13150)
    (hb : netB r = -3269) (hg : gross r = 97181) :
    -97179 ≤ score r ∧ score r ≤ 97179 := by
  obtain ⟨k, q, _, hs, _⟩ := route_summary r hn
  rw [ha, hb] at hs
  rcases hn with ⟨hab, hba, hbc, hcb, hca, hac⟩
  unfold gross at hg
  unfold score at hs ⊢
  omega
