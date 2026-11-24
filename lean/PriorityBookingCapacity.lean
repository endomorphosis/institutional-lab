import Std

namespace PriorityBookingCapacity

/-- A four-cell law is feasible exactly when every implied count is nonnegative.
    b and c are marginal claim counts, while quiet is the neither-claim count. -/
def Feasible (n b c quiet : Int) : Prop :=
  0 ≤ quiet ∧ 0 ≤ n - c - quiet ∧ 0 ≤ n - b - quiet ∧ 0 ≤ b + c - n + quiet

theorem sharp_quiet_bounds (n b c quiet : Int) :
    Feasible n b c quiet ↔ max 0 (n - b - c) ≤ quiet ∧ quiet ≤ min (n - b) (n - c) := by
  unfold Feasible
  rw [Int.max_def, Int.min_def]
  split <;> split <;> omega

/-- Under full build, both slots are occupied in every nonquiet state,
    even if only one has a priority claim. Units clear the probability denominator. -/
def fullNet (r k n quiet : Int) : Int := (n - quiet) * r - n * k

def payoff (r k n quiet : Int) (own other : Bool) : Int :=
  if own then (if other then fullNet r k n quiet else n * (r - k)) else 0

def Nash (rB kB rC kC n quiet : Int) (b c : Bool) : Prop :=
  payoff rB kB n quiet (!b) c ≤ payoff rB kB n quiet b c ∧
  payoff rC kC n quiet (!c) b ≤ payoff rC kC n quiet c b

theorem full_build_iff (rB kB rC kC n quiet : Int) :
    Nash rB kB rC kC n quiet true true ↔
      n * kB ≤ (n - quiet) * rB ∧ n * kC ≤ (n - quiet) * rC := by
  simp [Nash, payoff, fullNet]
  omega

theorem unique_full_build_when_profitable (rB kB rC kC n quiet : Int)
    (solo : 0 < n * (rB - kB) ∨ 0 < n * (rC - kC))
    (bothB : 0 < fullNet rB kB n quiet) (bothC : 0 < fullNet rC kC n quiet)
    (b c : Bool) :
    Nash rB kB rC kC n quiet b c ↔ b = true ∧ c = true := by
  rcases solo with h | h <;> cases b <;> cases c <;> simp [Nash, payoff] <;> omega

theorem asymmetric_build_when_full_loses (rB kB rC kC n quiet : Int)
    (soloB : 0 < n * (rB - kB)) (soloC : 0 < n * (rC - kC))
    (bothB : fullNet rB kB n quiet < 0) (bothC : fullNet rC kC n quiet < 0)
    (b c : Bool) :
    Nash rB kB rC kC n quiet b c ↔ b ≠ c := by
  cases b <;> cases c <;> simp [Nash, payoff] <;> omega

theorem pinned_overlap_threshold (n quiet : Int) :
    Nash 5 2 5 2 n quiet true true ↔ 5 * quiet ≤ 3 * n := by
  rw [full_build_iff]
  omega

end PriorityBookingCapacity
