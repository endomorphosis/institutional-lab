import Std

namespace ReceivingCapacityGame

structure Side where
  arrivalSurplus : Int
  slotCost : Int
  readyReward : Int := 0

/-- An extra slot gets one arrival if installed alone. When both install,
    the origin switches to service and neither extra slot fills. -/
def payoff (s : Side) (own other : Bool) : Int :=
  if own then s.readyReward - s.slotCost + (if other then 0 else s.arrivalSurplus) else 0

def Nash (b c : Side) (buildB buildC : Bool) : Prop :=
  payoff b (!buildB) buildC ≤ payoff b buildB buildC ∧
  payoff c (!buildC) buildB ≤ payoff c buildC buildB

theorem pure_asymmetric_only (b c : Side) (buildB buildC : Bool)
    (rb : b.readyReward = 0) (rc : c.readyReward = 0)
    (kb : 0 < b.slotCost) (kc : 0 < c.slotCost)
    (vb : b.slotCost < b.arrivalSurplus) (vc : c.slotCost < c.arrivalSurplus) :
    Nash b c buildB buildC ↔ buildB ≠ buildC := by
  cases buildB <;> cases buildC <;> simp [Nash, payoff, rb, rc] <;> omega

/-- Arrival surplus alone drops out exactly at the full-build profile. -/
theorem full_build_iff_rewards_cover_cost (b c : Side) :
    Nash b c true true ↔ b.slotCost ≤ b.readyReward ∧ c.slotCost ≤ c.readyReward := by
  simp [Nash, payoff]
  omega

theorem no_arrival_only_reward_stabilizes_full_build (b c : Side)
    (h : 0 < b.slotCost) (g : b.readyReward = 0) :
    ¬ Nash b c true true := by
  rw [full_build_iff_rewards_cover_cost]
  omega

/-- Multiply the mixed investment advantage by its probability denominator.
    The opponent's investment probability is p / den. -/
def scaledAdvantage (r k den p : Int) : Int :=
  (den - p) * r - den * k

theorem mixed_indifference_numerator (r k p : Int) (hr : 0 < r) :
    scaledAdvantage r k r p = 0 ↔ p = r - k := by
  have e : scaledAdvantage r k r p = (r - k - p) * r := by
    simp only [scaledAdvantage, Int.sub_mul]
    rw [Int.mul_comm r k]
    omega
  rw [e]
  constructor
  · intro h
    obtain hz | hz := Int.mul_eq_zero.mp h <;> omega
  · intro h
    have hz : r - k - p = 0 := by omega
    simp [hz]

theorem strictly_interior_probability (r k : Int) (hk : 0 < k) (hr : k < r) :
    0 < r - k ∧ r - k < r := by omega

end ReceivingCapacityGame
