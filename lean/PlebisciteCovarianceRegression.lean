import PlebisciteCovariance

-- Printed "anything" marginal standard errors, in thousandths.
example : (56-48 : Int)^2 = 64 ∧ (56+48 : Int)^2 = 10816 := by decide

-- Same printed shift, two admissible pair covariances either side
-- of the 1.96 diagnostic. Squared scale compares (25Δ)^2 to 49^2V.
example : (25*66 : Int)^2 > 49^2*(56^2+48^2-2*(56*48)) ∧
          (25*66 : Int)^2 ≤ 49^2*(56^2+48^2) := by decide
