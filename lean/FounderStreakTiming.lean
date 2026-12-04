import Std.Tactic

/-! Finite summation by parts for signed cutoff contrasts. A pair
carries one contrast and one drop in the nonincreasing cutoff weight.
This is a result about integer scores and weights on a common scale. -/
namespace FounderStreakTiming

def dropMass : List (Int × Int) → Int
  | [] => 0
  | (_, d) :: xs => d + dropMass xs

def cutoffScore : List (Int × Int) → Int
  | [] => 0
  | (x, d) :: xs => x * (d + dropMass xs) + cutoffScore xs

def prefixScore (start : Int) : List (Int × Int) → Int
  | [] => 0
  | (x, d) :: xs => d * (start + x) + prefixScore (start + x) xs

theorem prefix_expansion (start : Int) (xs : List (Int × Int)) :
    prefixScore start xs = start * dropMass xs + cutoffScore xs := by
  induction xs generalizing start with
  | nil => simp [prefixScore, dropMass, cutoffScore]
  | cons pair xs ih =>
    obtain ⟨x,d⟩ := pair
    simp only [prefixScore, dropMass, cutoffScore, ih, Int.add_mul, Int.mul_add]
    have h₁ := Int.mul_comm d start
    have h₂ := Int.mul_comm d x
    omega

def nonpositivePrefixes (start : Int) : List (Int × Int) → Prop
  | [] => True
  | (x, d) :: xs => start + x ≤ 0 ∧ 0 ≤ d ∧ nonpositivePrefixes (start + x) xs

/-- Nonpositive prefix sums rule out a strictly positive score under
any nonnegative sequence of drops in the cutoff weights. -/
theorem prefix_sign (start : Int) (xs : List (Int × Int))
    (h : nonpositivePrefixes start xs) : prefixScore start xs ≤ 0 := by
  induction xs generalizing start with
  | nil => simp [prefixScore]
  | cons pair xs ih =>
    obtain ⟨x,d⟩ := pair
    have ⟨hx, hd, ht⟩ := h
    have hp : d * (start + x) ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos hd hx
    have hrest := ih (start + x) ht
    simp only [prefixScore]
    omega

theorem cutoff_sign (xs : List (Int × Int))
    (h : nonpositivePrefixes 0 xs) : cutoffScore xs ≤ 0 := by
  have hp := prefix_sign 0 xs h
  simpa [prefix_expansion] using hp

end FounderStreakTiming
