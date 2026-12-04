import Std.Tactic

/-! Compare two policies over the same pair of stable routes. All
payoffs and feasible route labels are supplied, not inferred. -/
namespace StablePolicyCoupling

def level (first second : Int) (route : Bool) : Int :=
  if route then second else first

def margin (r0 r1 e0 e1 : Int) (restrain extract : Bool) : Int :=
  level e0 e1 extract - level r0 r1 restrain

/-- With a common deterministic route, the appropriate test compares
the two payoff pairs on the diagonal, not their separate extrema. -/
theorem shared_strict (r0 r1 e0 e1 : Int) :
    (∀ route, margin r0 r1 e0 e1 route route < 0) ↔
      e0 < r0 ∧ e1 < r1 := by
  constructor
  · intro h
    have h0 := h false
    have h1 := h true
    simp [margin, level] at h0 h1
    exact ⟨by omega, by omega⟩
  · rintro ⟨h0, h1⟩ route
    cases route <;> simp [margin, level] <;> omega

/-- A constant change g on each matched route gives g, regardless of
how that common route is chosen. -/
theorem common_offset (r0 r1 e0 e1 g : Int)
    (h0 : e0 - r0 = g) (h1 : e1 - r1 = g) (route : Bool) :
    margin r0 r1 e0 e1 route route = g := by
  cases route <;> simpa [margin, level] using (by
    first | exact h0 | exact h1)

def weightedSum (r0 r1 e0 e1 n00 n01 n10 n11 : Int) : Int :=
  n00 * (e0 - r0) + n01 * (e1 - r0) + n10 * (e0 - r1) + n11 * (e1 - r1)

/-- Equal marginal route frequencies need not give the same joint
route, but with a constant matched change they preserve the mean.
Counts may be scaled by a common positive denominator. -/
theorem equal_marginal_sum (r0 r1 e0 e1 g n00 n01 n10 n11 : Int)
    (h0 : e0 - r0 = g) (h1 : e1 - r1 = g) (h : n01 = n10) :
    weightedSum r0 r1 e0 e1 n00 n01 n10 n11 =
      (n00 + n01 + n10 + n11) * g := by
  have he : (e1 - r0) + (e0 - r1) = g + g := by omega
  have hx : n01 * ((e1 - r0) + (e0 - r1)) = n01 * (g + g) := congrArg (n01 * ·) he
  simp only [Int.mul_add] at hx
  have hy : n01 * (e0 - r1) = n10 * (e0 - r1) := congrArg (· * (e0 - r1)) h
  simp only [weightedSum, h0, h1, Int.add_mul]
  have hz : n01 * g = n10 * g := congrArg (· * g) h
  omega

end StablePolicyCoupling
