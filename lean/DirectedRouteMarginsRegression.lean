import DirectedRouteMargins

open DirectedRouteMargins

example (a b : Nat) (ha : a ≤ 105107) (hb : b ≤ 110629) :
    -110629 ≤ (a : Int) - (b : Int) ∧ (a : Int) - (b : Int) ≤ 105107 :=
  net_bounded a b 105107 110629 ha hb

example : 105107 ≤ min 105107 140000 :=
  cell_bounded 105107 0 34893 105107 140000 (by decide) (by decide)
