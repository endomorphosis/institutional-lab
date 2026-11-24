import Lean

namespace NoisyExitCapacity

/-- Scaled pointwise lower envelope for pooled settlement. -/
theorem clippedLower {n c k : Nat} (hc : c ≤ n) (hk : k ≤ n) :
    c * k ≤ n * min c k := by
  by_cases h : k ≤ c
  · rw [Nat.min_eq_right h]
    exact Nat.mul_le_mul_right k hc
  · have h' : c ≤ k := by omega
    rw [Nat.min_eq_left h', Nat.mul_comm n c]
    exact Nat.mul_le_mul_left c hk

/-- Individual upper envelopes imply the two upper expectation bounds. -/
theorem clippedUpper (c k : Nat) : min c k ≤ k ∧ min c k ≤ c :=
  ⟨Nat.min_le_right .., Nat.min_le_left ..⟩

/-- Integer masses for the five possible flag counts; common denominator is external. -/
structure Law where
  a : Nat
  b : Nat
  c : Nat
  d : Nat
  e : Nat
  deriving DecidableEq, Repr

def weight (q : Law) : Nat := q.a + q.b + q.c + q.d + q.e
def flags (q : Law) : Nat := q.b + 2*q.c + 3*q.d + 4*q.e
def pairs (q : Law) : Nat := 2*q.c + 6*q.d + 12*q.e
def settled (q : Law) : Nat := q.b + 2*q.c + 2*q.d + 2*q.e

theorem weightedEnvelopes (q : Law) :
    flags q ≤ 2 * settled q ∧ settled q ≤ flags q ∧ settled q ≤ 2 * weight q := by
  cases q
  simp only [flags, settled, weight]
  omega

/-- Exactly the service advantage, as an integer numerator. -/
def serviceMargin (denom : Nat) (display service : Law) : Int :=
  3 * ((settled display : Int) - (settled service : Int)) - 4 * (denom : Int)

/-- Four potential recipients, two spare slots, flag probabilities 3/5 and 1/5.
    The signed difference in expected exits, scaled by ten, is in [4, 16]. -/
theorem exampleGapBounds (display service : Law) (hd : weight display = 10)
    (hs : flags service = 8) (hd' : flags display = 24) :
    (4 : Int) ≤ (settled display : Int) - (settled service : Int) ∧
      (settled display : Int) - (settled service : Int) ≤ 16 := by
  have di := weightedEnvelopes display
  have si := weightedEnvelopes service
  omega

theorem boundsAttained :
    ∃ dl sl du su : Law,
      weight dl = 10 ∧ weight sl = 10 ∧ weight du = 10 ∧ weight su = 10 ∧
      flags dl = 24 ∧ flags sl = 8 ∧ flags du = 24 ∧ flags su = 8 ∧
      (settled dl : Int) - (settled sl : Int) = 4 ∧
      (settled du : Int) - (settled su : Int) = 16 := by
  exact ⟨⟨4,0,0,0,6⟩, ⟨2,8,0,0,0⟩, ⟨0,0,6,4,0⟩, ⟨8,0,0,0,2⟩, by decide⟩

/-- Sharp bounds on display settlement at the matched first two moments.
    The normalization is in tenths; the integer argument scales to any multiple. -/
theorem matchedPairwiseBounds (q : Law) (scale : Nat)
    (hflags : flags q = 24 * scale) (hpairs : pairs q = 48 * scale) :
    16 * scale ≤ settled q ∧ settled q ≤ 18 * scale := by
  cases q
  simp only [flags, pairs, settled] at *
  omega

/-- Positive pairwise display dependence, identical in both worlds, is insufficient. -/
theorem equalPairwiseOppositeIncentives :
    ∃ d₁ d₂ s : Law,
      weight d₁ = 10 ∧ weight d₂ = 10 ∧ weight s = 10 ∧
      flags d₁ = 24 ∧ flags d₂ = 24 ∧ flags s = 8 ∧
      pairs d₁ = 48 ∧ pairs d₂ = 48 ∧ pairs s = 24 ∧
      serviceMargin 10 d₁ s = -4 ∧ serviceMargin 10 d₂ s = 2 := by
  exact ⟨⟨0,4,0,4,2⟩, ⟨1,0,6,0,3⟩, ⟨8,0,0,0,2⟩, by decide⟩

end NoisyExitCapacity
