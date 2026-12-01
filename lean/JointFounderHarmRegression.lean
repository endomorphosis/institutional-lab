import JointFounderHarm

namespace JointFounderHarm

-- Equal ecology mix, exit open, neo-monarchy minus resident-vote counts.
-- Only-streak = -4; only-dead = -12; both = 1, denominator = 480.
private def observed : Excess := ⟨-4, -12, 1⟩

example : loss observed 1 1 100 = 84 ∧ loss observed 50 50 100 = -700 := by
  decide

example (s d : Int) (hs : 0 ≤ s) (sd : s ≤ 100) (hd : 0 ≤ d) (dk : d ≤ 100) :
    -1500 ≤ loss observed s d 100 ∧ loss observed s d 100 ≤ 100 := by
  exact four_corner_envelope observed s d 100 (-15) 1 hs sd hd dk
    (by decide) (by decide) (by decide) (by decide)

end JointFounderHarm
