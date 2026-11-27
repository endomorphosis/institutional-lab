import PairedReaderOverlap

open PairedReaderOverlap

example : ¬ ∃ p q : Int, p+q = 64226 ∧ 487118*14204 = p*q :=
  positive_margin_rules_out_exact_fit 487118 35818 14204 (by decide)

example : margin 16 8 4 = 0 := by decide
example : 0 < margin 4 0 2 := by decide
