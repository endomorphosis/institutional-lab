import IssuedPaymentDeadline
open IssuedPaymentDeadline

example : ∃ a : Nat, a ≤ 10 ∧ 22 = 15+a :=
  tail_every_integer_attainable 15 10 22 (by decide) (by decide)

example : ∀ a b : Int, a ≤ 5 → 9 ≤ b → a < b :=
  fun a b ha hb => disjoint_intervals_imply_increase 5 9 a b ha hb (by decide)
