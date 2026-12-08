import Lean

namespace UkRecallReplacement

inductive Route where
  | failed | passed | resigned
  deriving DecidableEq

def thresholdPassed : Route → Nat
  | .passed => 1
  | _ => 0

def followupVacancy : Route → Nat
  | .failed => 0
  | _ => 1

theorem threshold_pass_not_more_than_vacancy (r : Route) :
    thresholdPassed r ≤ followupVacancy r := by cases r <;> decide

theorem resignation_changes_vacancy_not_threshold_count :
    followupVacancy Route.resigned = 1 ∧ thresholdPassed Route.resigned = 0 := by decide

theorem one_bypass_adds_exactly_one (passed : Nat) :
    followupVacancy Route.resigned + passed = passed + 1 := by
  simp [followupVacancy,Nat.add_comm]

theorem same_party_does_not_identify_same_incumbent :
    ∃ (old new previousParty winnerParty : Nat),
      old ≠ new ∧ previousParty = winnerParty :=
  ⟨0,1,2,2,by decide,rfl⟩

theorem label_baseline_can_change_transition :
    ∃ (previousWinning finalSitting nextWinner : Nat),
      previousWinning = nextWinner ∧ finalSitting ≠ nextWinner :=
  ⟨0,1,0,rfl,by decide⟩

end UkRecallReplacement
