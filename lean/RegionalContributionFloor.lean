import Lean

namespace RegionalContributionFloor

-- Pool amounts are scaled by five; allocated capacities by forty.
def poolLoss5 (m d : Int) : Int := 2*m - 2*max (m-d) 0

def originLoss40 (m d : Int) : Int := 40*m - 8*(2*m) + 3*poolLoss5 m d

theorem pool_loss_exact (m d : Int) :
    poolLoss5 m d = 2*min d m := by
  unfold poolLoss5
  rw [Int.max_def, Int.min_def]
  split <;> split <;> omega

theorem origin_loss_exact (m d : Int) :
    originLoss40 m d = 24*m + 6*min d m := by
  rw [originLoss40, pool_loss_exact m d]
  omega

theorem internal_conservation (m d : Int) :
    -(originLoss40 m d) + (40*m - 8*(2*max (m-d) 0) - poolLoss5 m d)
      - 4*poolLoss5 m d = 0 := by
  unfold originLoss40 poolLoss5
  omega

theorem saturates_at_outside (m d : Int) (hd : m ≤ d) :
    originLoss40 m d = 30*m := by
  rw [origin_loss_exact m d, Int.min_def]
  split <;> omega

theorem threshold_100_70 (d : Int) :
    2800 ≤ originLoss40 100 d ↔ 67 ≤ d := by
  rw [origin_loss_exact 100 d, Int.min_def]
  split <;> omega

end RegionalContributionFloor
