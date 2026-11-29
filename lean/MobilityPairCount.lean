import Std

/-! A deterministic accounting identity for an ordered Boolean observation
history. Each positive entry pairs with each later positive entry exactly once.
There is no independence or survey assumption. -/
namespace MobilityPairCount

def positives : List Bool → Nat
  | [] => 0
  | false :: tail => positives tail
  | true :: tail => positives tail + 1

def unorderedPairs : List Bool → Nat
  | [] => 0
  | false :: tail => unorderedPairs tail
  | true :: tail => positives tail + unorderedPairs tail

/-- Twice the number of unordered positive pairs plus the diagonal equals
the number of ordered positive pairs with replacement. -/
theorem twicePairs_add_diagonal (flags : List Bool) :
    2 * unorderedPairs flags + positives flags = positives flags * positives flags := by
  induction flags with
  | nil => rfl
  | cons head tail ih =>
    cases head
    · exact ih
    · simp only [positives, unorderedPairs, Nat.add_mul, Nat.mul_add, Nat.one_mul, Nat.mul_one]
      omega

end MobilityPairCount
