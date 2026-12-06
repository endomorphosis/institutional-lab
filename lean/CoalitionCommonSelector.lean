import Std

namespace CoalitionCommonSelector

-- Both observations receive the same output when their declared inputs agree.
theorem matched_cannot_reproduce_disagreement {Input Output : Type}
    (f : Input → Output) {a b : Input} {x y : Output}
    (same : a = b) (different : x ≠ y) :
    ¬ (f a = x ∧ f b = y) := by
  intro h
  exact different (h.1.symm.trans ((congrArg f same).trans h.2))

def bit (b : Bool) : Nat := if b then 1 else 0

-- Forced: one lawful, one capture, four incumbent. The free-rider round
-- can select lawful; the capture round can select capture. The pair adds
-- two lawful or two incumbent. Report just the first two counts.
def totals (pair freeRider capture : Bool) : Nat × Nat :=
  (1 + 2 * bit pair + bit freeRider, 1 + bit capture)

-- Recorded: the pair disagrees; free-rider selects lawful; capture selects capture.
def edits (freeRider capture : Bool) : Nat :=
  1 + bit (!freeRider) + bit (!capture)

theorem at_least_one_change (freeRider capture : Bool) : 1 ≤ edits freeRider capture := by
  unfold edits
  omega

theorem keeping_counts_needs_two_changes (pair freeRider capture : Bool)
    (h : totals pair freeRider capture = (3, 2)) : edits freeRider capture = 2 := by
  cases pair <;> cases freeRider <;> cases capture <;>
    simp_all [totals, edits, bit]

theorem one_change_attainable : edits true true = 1 := by decide

theorem counts_preserved_with_two :
    totals true false true = (3, 2) ∧ edits false true = 2 := by decide

end CoalitionCommonSelector
