import RegimePlacement

namespace RegimeExitLevels

theorem cohort_changes_sum_to_world_change
    (neoOff voteOff hereditaryOff neoOn voteOn hereditaryOn : Int) :
    (neoOn + voteOn + hereditaryOn) - (neoOff + voteOff + hereditaryOff) =
      (neoOn - neoOff) + (voteOn - voteOff) + (hereditaryOn - hereditaryOff) := by
  omega

theorem relative_improvement_can_coexist_with_aggregate_decline
    (neoOff voteOff hereditaryOff neoOn voteOn hereditaryOn : Int)
    (hN : 0 ≤ neoOn - neoOff)
    (hV : neoOn - neoOff < voteOff - voteOn)
    (hH : hereditaryOn ≤ hereditaryOff) :
    0 < RegimePlacement.exitInteraction neoOff voteOff neoOn voteOn ∧
      neoOn + voteOn + hereditaryOn < neoOff + voteOff + hereditaryOff := by
  rw [RegimePlacement.interaction_eq_differential_exit]
  constructor <;> omega

end RegimeExitLevels
