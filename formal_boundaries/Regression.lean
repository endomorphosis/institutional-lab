import RationalTailDecay
open StabilityLimits

-- These check the exact integer arithmetic used by the Python bridge.
example : 1*2*1*1^2 < 1*2^2*(2-1) := by decide
example (rs : List Nat) (h : ∀ r ∈ rs, r ≤ 1) :
    1*2*1^2*(2-1)*weighted 1 2 rs < 1*2^(2+rs.length)*(2-1) := by
  exact discounted_profitable_all_finite_tails 1 2 1 1 1 2 rs (by decide) (by decide) h (by decide)
example : ¬ (1*2*1*1^0 < 2*2^0*(2-1)) := by decide
example : regret 4 [1,4,3] = 0 := by decide
example : regret 4 [1,4,3,5] = 1 := by decide
example : openReturn 10 2 4 < barrierReturn 10 2 1 1 := by decide
example : ¬ (openReturn 10 2 2 < barrierReturn 10 2 1 1) := by decide
example : liveMassNumerator 2 3 = 8 ∧ liveMassNumerator 2 4 = 16 ∧ (16 : Nat) < 3*8 := by decide

-- Linear envelope A+B*t, discount 1/2, H=0: worst tail bound is 4.
example : 1*2*1^0*((2-1)*(1+1*0)+1*1) < 5*2^0*(2-1)^2 := by decide
example : ¬ (1*2*1^0*((2-1)*(1+1*0)+1*1) < 4*2^0*(2-1)^2) := by decide
example (rs : List Nat) (h : linearlyBounded 1 1 rs) :
    1*2*1^0*(2-1)^2*weighted 1 2 rs < 5*2^(0+rs.length)*(2-1)^2 := by
  exact linear_discounted_profitable_all_finite_tails 1 2 1 1 5 1 0 rs
    (by decide) (by decide) h (by decide)

open RationalTailDecay StabilityLimits

example : cutoff 1 2 1 1 1 = 26 := by decide
example : linearConstant 1 2 1 1 = 6 := by decide
example : 1*2*1^52*((2-1)*(1+1*52)+1*1) < 2^52*(2-1)^2 := by decide
example : ∃ H, ∀ rs : List Nat, linearlyBounded (1+1*H) 1 rs →
    2*1^H*weighted 1 2 rs < 2^(H+rs.length) := by
  simpa only [Nat.one_mul] using uniform_finite_linear_tail_small 1 2 1 1 1 (by decide)
example : ∃ n, 100*2^n < 3^n := survival_rational_tends_zero 2 3 100 (by decide)
example : ∃ n, 100*0^n < 1^n := survival_rational_tends_zero 0 1 100 (by decide)
