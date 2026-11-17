import Std

namespace DecompositionOrder

/-- Integer numerators with a shared denominator for weights and rates. -/
def change (w0 w1 r0 r1 : Int) : Int := w1*r1-w0*r0
def compositionFirst (w0 w1 r0 : Int) : Int := (w1-w0)*r0
def compositionLast (w0 w1 r1 : Int) : Int := (w1-w0)*r1
def rateFirst (w0 r0 r1 : Int) : Int := w0*(r1-r0)
def rateLast (w1 r0 r1 : Int) : Int := w1*(r1-r0)
def interaction (w0 w1 r0 r1 : Int) : Int := (w1-w0)*(r1-r0)

/-- Composition first, followed by rates at target weights, gives the change. -/
theorem composition_first_path (w0 w1 r0 r1 : Int) :
    compositionFirst w0 w1 r0 + rateLast w1 r0 r1 = change w0 w1 r0 r1 := by
  unfold compositionFirst rateLast change
  simp only [Int.sub_mul, Int.mul_sub]
  omega

/-- Rates first, followed by composition at target rates, gives the change. -/
theorem rate_first_path (w0 w1 r0 r1 : Int) :
    rateFirst w0 r0 r1 + compositionLast w0 w1 r1 = change w0 w1 r0 r1 := by
  unfold rateFirst compositionLast change
  simp only [Int.sub_mul, Int.mul_sub]
  omega

/-- Moving the interaction to composition changes its endpoint attribution. -/
theorem composition_order_gap (w0 w1 r0 r1 : Int) :
    compositionLast w0 w1 r1 - compositionFirst w0 w1 r0 = interaction w0 w1 r0 r1 := by
  unfold compositionLast compositionFirst interaction
  simp only [Int.mul_sub]

/-- The same interaction is reallocated away from the rate term. -/
theorem rate_order_gap (w0 w1 r0 r1 : Int) :
    rateLast w1 r0 r1 - rateFirst w0 r0 r1 = interaction w0 w1 r0 r1 := by
  unfold rateLast rateFirst interaction
  simp only [Int.sub_mul]

/-- The doubled midpoint composition numerator is the sum of both paths. -/
theorem composition_midpoint (w0 w1 r0 r1 : Int) :
    compositionFirst w0 w1 r0 + compositionLast w0 w1 r1 = (w1-w0)*(r1+r0) := by
  unfold compositionFirst compositionLast
  simp only [Int.mul_add]
  omega

/-- The doubled midpoint rate numerator is the sum of both paths. -/
theorem rate_midpoint (w0 w1 r0 r1 : Int) :
    rateFirst w0 r0 r1 + rateLast w1 r0 r1 = (w1+w0)*(r1-r0) := by
  unfold rateFirst rateLast
  simp only [Int.add_mul]
  omega

/-- Denominator-cleared symmetric decomposition; no integer division is used. -/
theorem symmetric_identity (w0 w1 r0 r1 : Int) :
    (w1-w0)*(r1+r0) + (w1+w0)*(r1-r0) = 2 * change w0 w1 r0 r1 := by
  rw [← composition_midpoint, ← rate_midpoint]
  have h0 := composition_first_path w0 w1 r0 r1
  have h1 := rate_first_path w0 w1 r0 r1
  omega

end DecompositionOrder
