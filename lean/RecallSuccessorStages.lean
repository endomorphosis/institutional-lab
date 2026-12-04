import Std

namespace RecallSuccessorStages

def threshold15 (previousVotes : Int) : Int := (15 * previousVotes + 99) / 100

theorem threshold_iff (previousVotes valid : Int) :
    threshold15 previousVotes ≤ valid ↔ 15 * previousVotes ≤ 100 * valid := by
  unfold threshold15
  omega

-- A count-only stress on returned ballots. Assign x unmarked ballots to
-- Yes, the rest to No. Not a statement about which ballots legally count.
theorem majority_under_every_completion (yes no unmarked : Int) (h : 0 ≤ unmarked) :
    (∀ x : Int, 0 ≤ x → x ≤ unmarked → no + (unmarked - x) < yes + x) ↔
      no + unmarked < yes := by
  constructor
  · intro every
    have worst := every 0 (by decide) h
    omega
  · intro worst x hx hxu
    omega

-- An eventual in-office observation supplies an upper bound for the start
-- date, not the date itself. A recorded selection supplies a lower bound
-- only under the stated premise that this specific tenure follows it.
theorem installation_window (selection start observed : Nat)
    (afterSelection : selection ≤ start) (byObservation : start ≤ observed) :
    start - selection ≤ observed - selection := by omega

end RecallSuccessorStages
