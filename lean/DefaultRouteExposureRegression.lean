import DefaultRouteExposure

namespace DefaultRouteExposure

example : ∃ r : Loads, automaticTotal r = 191628 ∧ activeTotal r = 182167 ∧
    r.automaticChanged = 0 ∧ r.activeChanged = 182167 := by
  exact (exposure_rectangle 191628 182167 0 182167).2 (by decide)

example : ∃ r : Loads, automaticTotal r = 191628 ∧ activeTotal r = 182167 ∧
    r.automaticChanged = 191628 ∧ r.activeChanged = 0 := by
  exact (exposure_rectangle 191628 182167 191628 0).2 (by decide)

example : ¬ (∃ r : Loads, automaticTotal r = 191628 ∧ activeTotal r = 182167 ∧
    r.automaticChanged = 191629 ∧ r.activeChanged = 0) := by
  intro h
  have hBound := (exposure_rectangle 191628 182167 191629 0).1 h
  omega

end DefaultRouteExposure
