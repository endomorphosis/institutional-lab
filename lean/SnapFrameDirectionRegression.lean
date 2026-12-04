import SnapFrameDirection

open SnapFrameDirection

example (a b c d : Int) (ha : compatible 901 a) (hb : compatible 676 b)
    (hc : compatible 3328 c) (hd : compatible 5021 d) : b < a ∧ c < d :=
  opposed_frames 901 676 3328 5021 (by decide) (by decide) a b c d ha hb hc hd

example : ¬ (∀ a b, compatible 1093 a → compatible 1092 b → b < a) := by
  intro h
  have hh := (robust_decline_iff 1093 1092).mp h
  omega
