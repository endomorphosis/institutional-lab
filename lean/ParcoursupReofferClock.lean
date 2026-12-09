import Std

namespace ParcoursupReofferClock

def timely (release offer limit : Nat) : Bool :=
  decide (release ≤ offer ∧ offer ≤ release + limit)

def countTwo (r0 r1 o0 o1 limit : Nat) : Nat :=
  (if timely r0 o0 limit then 1 else 0) +
  (if timely r1 o1 limit then 1 else 0)

def projectOffers (a b : Nat) : Nat × Nat :=
  (min a b, max a b)

theorem before_release_is_not_timely {r o d : Nat} (h : o < r) :
    timely r o d = false := by
  simp [timely, Nat.not_le.mpr h]

theorem inclusive_clock (r d : Nat) : timely r (r + d) d = true := by
  simp [timely]

theorem one_tick_after_is_late (r d : Nat) : timely r (r + d + 1) d = false := by
  unfold timely
  have h : ¬ (r ≤ r + d + 1 ∧ r + d + 1 ≤ r + d) := by omega
  simp [h]

theorem reordering_preserves_offer_projection (a b : Nat) :
    projectOffers a b = projectOffers b a := by
  simp [projectOffers, Nat.min_comm, Nat.max_comm]

theorem both_matchings_ordered_same_observables_different_timing :
    (0 ≤ 2 ∧ 1 ≤ 3) ∧ (0 ≤ 3 ∧ 1 ≤ 2) ∧
    projectOffers 2 3 = projectOffers 3 2 ∧
    countTwo 0 1 2 3 2 = 2 ∧ countTwo 0 1 3 2 2 = 1 := by decide

end ParcoursupReofferClock
