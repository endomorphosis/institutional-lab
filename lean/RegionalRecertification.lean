import Lean

namespace RegionalRecertification

-- If the revaluation multiplier is n/d, this is the origin loss
-- times the positive normalization denominator.
def scaledLoss (n d : Int) := 210*(3*n+5*d)-1200*n

theorem positive_denominator (n d : Int) (hn : 0 < n) (hd : 0 < d) :
    0 < 3*n+5*d := by omega

theorem normalized_loss (n d : Int) :
    scaledLoss n d = 1050*d-570*n := by
  unfold scaledLoss
  omega

theorem no_loss_cutoff (n d : Int) :
    scaledLoss n d ≤ 0 ↔ 35*d ≤ 19*n := by
  rw [normalized_loss]
  omega

theorem strict_gain_cutoff (n d : Int) :
    scaledLoss n d < 0 ↔ 35*d < 19*n := by
  rw [normalized_loss]
  omega

def rounded (n d : Nat) := (2*n+d)/(2*d)

end RegionalRecertification
