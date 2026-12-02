import Std

namespace DiversionCutoffMoments

/-- Weights and payoffs are separately scaled to integers. -/
def cash (a b c d e f g : Int) : Int :=
  200000*a + 20000*b - 142000*c + 3800*d + 135020*e + 16922*f + 16922*g

/-- Quadratic envelopes are checked on the seven retained cutoff scores. -/
theorem pointwise_certificates :
    let rows : List (Int × Int) :=
      [(1,200000), (2,20000), (3,-142000), (4,3800), (5,135020), (6,16922), (7,16922)]
    rows.all (fun (h, s) => decide
      (-1136356 + 470691*h - 46413*h*h ≤ s ∧ s ≤ 462020 - 311175*h + 49155*h*h)) = true := by
  decide

/-- The certificates yield sharp numerical bounds for integer scaled mass
    with first and second moments 4 and 17 times the total mass. -/
theorem expected_bounds (a b c d e f g mass : Int)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (he : 0 ≤ e) (hf : 0 ≤ f) (hg : 0 ≤ g)
    (total : a+b+c+d+e+f+g = mass)
    (first : a+2*b+3*c+4*d+5*e+6*f+7*g = 4*mass)
    (second : a+4*b+9*c+16*d+25*e+36*f+49*g = 17*mass) :
    -42613*mass ≤ cash a b c d e f g ∧ cash a b c d e f g ≤ 52955*mass := by
  have low : 0 ≤ 912078*a + 400626*b + 78246*e + 132678*g := by omega
  have high : 0 ≤ 16290*b + 112890*c + 347628*f + 675468*g := by omega
  have lcert : cash a b c d e f g -
      (-1136356*(a+b+c+d+e+f+g) + 470691*(a+2*b+3*c+4*d+5*e+6*f+7*g)
        - 46413*(a+4*b+9*c+16*d+25*e+36*f+49*g)) =
      912078*a + 400626*b + 78246*e + 132678*g := by
    unfold cash
    omega
  have ucert : 462020*(a+b+c+d+e+f+g) - 311175*(a+2*b+3*c+4*d+5*e+6*f+7*g)
      + 49155*(a+4*b+9*c+16*d+25*e+36*f+49*g) - cash a b c d e f g =
      16290*b + 112890*c + 347628*f + 675468*g := by
    unfold cash
    omega
  rw [total, first, second] at lcert ucert
  omega

theorem attainable_scores :
    cash 0 0 4 6 0 2 0 = -42613*12 ∧ cash 1 0 0 8 3 0 0 = 52955*12 := by
  decide

end DiversionCutoffMoments
