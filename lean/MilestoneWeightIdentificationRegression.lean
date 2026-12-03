import MilestoneWeightIdentification

namespace MilestoneWeightIdentification

-- Synthetic integer units, never an amount in the Hungary payment request.
example : 0 < 1 ∧ ∃ passing : List Nat,
    passing.length = 119 ∧ positiveWeights passing ∧ passing.sum + 1 = 12000 :=
  (unresolved_weight_interval 118 12000 1).2 (by decide)

example : 0 < 11881 ∧ ∃ passing : List Nat,
    passing.length = 119 ∧ positiveWeights passing ∧ passing.sum + 11881 = 12000 :=
  (unresolved_weight_interval 118 12000 11881).2 (by decide)

example : ¬ (0 < 11882 ∧ ∃ passing : List Nat,
    passing.length = 119 ∧ positiveWeights passing ∧ passing.sum + 11882 = 12000) := by
  intro h
  have hh := (unresolved_weight_interval 118 12000 11882).1 h
  omega

end MilestoneWeightIdentification
