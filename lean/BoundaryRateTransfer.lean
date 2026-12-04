import Std

namespace BoundaryRateTransfer

def magnitude (x : Int) : Int := if x < 0 then -x else x

theorem transferred_net_error (externalPred externalActual crossPred crossActual : Int) :
    (externalPred + crossPred) - (externalActual + crossActual) =
      (externalPred - externalActual) + (crossPred - crossActual) := by omega

-- Compare two distinct signed residuals after adding a common cross-boundary residual.
theorem lower_residual_closer_iff (a b t : Int) (h : a < b) :
    magnitude (a + t) < magnitude (b + t) ↔ 0 < a + b + 2*t := by
  unfold magnitude
  split <;> split <;> omega

theorem equal_error_iff (a b t : Int) (h : a < b) :
    magnitude (a + t) = magnitude (b + t) ↔ a + b + 2*t = 0 := by
  unfold magnitude
  split <;> split <;> omega

end BoundaryRateTransfer
