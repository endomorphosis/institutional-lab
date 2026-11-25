import Std.Tactic

namespace ProcurementWindowHold

/-- For a pending review that confirms late, old eligibility must survive and the
    physical seat must not have gone to an outside applicant. -/
def usable (extend reserve outside : Bool) : Nat :=
  if extend && (reserve || !outside) then 1 else 0

/-- Whether the hold displaced this otherwise feasible outside arrival. -/
def outsideBlocked (reserve outside : Bool) : Nat :=
  if reserve && outside then 1 else 0

theorem holdAloneCannotRestore (reserve outside : Bool) :
    usable false reserve outside = 0 := by
  simp [usable]

theorem quietSeatNeedsNoHold (reserve : Bool) :
    usable true reserve false = 1 ∧ outsideBlocked reserve false = 0 := by
  cases reserve <;> decide

theorem contestedSeatNeedsBoth (extend reserve : Bool) :
    usable extend reserve true = (if extend && reserve then 1 else 0) := by
  cases extend <;> cases reserve <;> decide

theorem eligibleLateGainEqualsOutsideDisplacement (reserve outside : Bool) :
    usable true reserve outside = usable true false outside + outsideBlocked reserve outside := by
  cases reserve <;> cases outside <;> decide

/-- Scale gain and losses by 400: confirmed gap 35/100, early share 3/4.
    Early confirmation moves two at 2 each; late movements depend on access. -/
def scaledAdvantage (lateMoves : Int) : Int :=
  1000 - (4 * 35 * 4 + 4 * 35 * 3 + 2 * 35 * lateMoves)

theorem threshold (lateMoves : Int) :
    scaledAdvantage lateMoves < 0 ↔ 1 ≤ lateMoves := by
  unfold scaledAdvantage
  omega

theorem marginalValue (lateMoves : Int) :
    scaledAdvantage lateMoves - scaledAdvantage (lateMoves + 1) = 70 := by
  unfold scaledAdvantage
  omega

end ProcurementWindowHold
