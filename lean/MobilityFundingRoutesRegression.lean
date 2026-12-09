import MobilityFundingRoutes
open MobilityFundingRoutes

example : routing .billing = ⟨.origin, .host, .host, .host⟩ := rfl
example : routing .absorption = ⟨.host, .host, .host, .host⟩ := rfl
example : routing .reciprocal = ⟨.origin, .origin, .origin, .host⟩ := rfl
example : billDue .absorption 10 = 0 ∧ billDue .reciprocal 10 = 0 := by decide
example : billDue .billing 10 = 10 ∧ settlement 10 8 3 = 3 := by decide
example : ownerPaid .billing 10 8 4 3 = 7 := by decide
example : ownerPaid .billing 10 8 4 0 = 4 := by decide
example : ownerPaid .billing 10 8 10 0 = 10 := by decide
example : resolveOrdinary false true = .billing := rfl
