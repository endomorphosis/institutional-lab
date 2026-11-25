import ProcurementProjectLink

namespace ProcurementExit

/-- Clearing receipts are charged only for completed moves. All event rates
    share an integer denominator; payoffs are scaled by that denominator. -/
def payoff (den gain finding penalty receipt moves : Int) : Int :=
  gain * den - finding * (penalty + receipt * moves)

theorem sameFindingNoDiscipline (den gain finding penalty receipt moves : Int)
    (h : 0 < gain * den) :
    payoff den 0 finding penalty receipt moves < payoff den gain finding penalty receipt moves := by
  simp only [payoff, Int.zero_mul]
  omega

theorem gap (den gain t f penalty receipt moves : Int) :
    payoff den gain t penalty receipt moves - payoff den 0 f penalty receipt moves =
      gain * den - (t - f) * (penalty + receipt * moves) := by
  simp only [payoff, Int.zero_mul, Int.sub_mul]
  omega

theorem strictDiscipline (den gain t f penalty receipt moves : Int) :
    payoff den gain t penalty receipt moves < payoff den 0 f penalty receipt moves ↔
    gain * den < (t - f) * (penalty + receipt * moves) := by
  have h := gap den gain t f penalty receipt moves
  omega

theorem closedDestinations (den gain finding penalty receipt : Int) :
    payoff den gain finding penalty receipt 0 = payoff den gain finding penalty 0 0 := by
  simp [payoff]

theorem complementary (den gain t f penalty receipt moves : Int)
    (penaltyAlone : (t - f) * penalty ≤ gain * den)
    (exitAlone : (t - f) * (receipt * moves) ≤ gain * den)
    (combined : gain * den < (t - f) * (penalty + receipt * moves)) :
    payoff den 0 f penalty 0 0 ≤ payoff den gain t penalty 0 0 ∧
    payoff den 0 f 0 receipt moves ≤ payoff den gain t 0 receipt moves ∧
    payoff den gain t penalty receipt moves < payoff den 0 f penalty receipt moves := by
  constructor
  · have h := gap den gain t f penalty 0 0
    simp only [Int.zero_mul, Int.add_zero] at h
    omega
  constructor
  · have h := gap den gain t f 0 receipt moves
    simp only [Int.zero_add] at h
    omega
  · exact (strictDiscipline den gain t f penalty receipt moves).2 combined

end ProcurementExit
