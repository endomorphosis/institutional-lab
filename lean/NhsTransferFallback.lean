import Lean

namespace NhsTransferFallback

-- Inputs are nonnegative masses in a common unit, and scaled gains.
def protectedGain (f gain cost : Int) : Int := f*gain-cost

def releasedGain (f b n gain burden lost cost : Int) : Int :=
  protectedGain f gain cost - b*min burden lost - n*lost

def moves (net offered : Int) : Int := if 0 < net then offered else 0

theorem protected_value_dominates (f b n g d l c : Int)
    (hb : 0 ≤ b) (hn : 0 ≤ n) (hd : 0 ≤ d) (hl : 0 ≤ l) :
    releasedGain f b n g d l c ≤ protectedGain f g c := by
  have hm : 0 ≤ min d l := by omega
  have h1 := Int.mul_nonneg hb hm
  have h2 := Int.mul_nonneg hn hl
  unfold releasedGain
  omega

theorem release_request_implies_protected_request (p r : Int)
    (h : r ≤ p) (take : 0 < r) : 0 < p := by omega

theorem clipping_preserves_protection (p r : Int) (h : r ≤ p) :
    max 0 r ≤ max 0 p := by omega

theorem strictly_improving_moves_do_not_fall (p r f : Int)
    (h : r ≤ p) (hf : 0 ≤ f) : moves r f ≤ moves p f := by
  unfold moves
  omega

theorem same_request_extra_moves_are_weakly_more (p r f b : Int)
    (hp : 0 < p) (hr : 0 < r) (hb : 0 ≤ b) :
    moves p f ≤ moves r (f+b) := by
  unfold moves
  omega

-- Gains are scaled by four; f=b=1 and n=2 are probability numerators.
theorem choosing_more_moves_can_lower_gain :
    protectedGain 1 8 0 = 8 ∧ releasedGain 1 1 2 8 1 3 0 = 1 ∧
    moves (protectedGain 1 8 0) 1 < moves (releasedGain 1 1 2 8 1 3 0) 2 := by decide

theorem protection_can_enable_more_moves :
    protectedGain 1 8 2 = 6 ∧ releasedGain 1 1 2 8 1 3 2 = -1 ∧
    moves (releasedGain 1 1 2 8 1 3 2) 2 < moves (protectedGain 1 8 2) 1 := by decide

theorem exact_request_tie_stays (offered : Int) : moves 0 offered = 0 := by
  simp [moves]

end NhsTransferFallback
