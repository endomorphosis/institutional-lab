import MobilityPairCount

/-! Deterministic accounting for chronological triples of positive flags. -/
namespace MobilityTripleCount

open MobilityPairCount

def unorderedTriples : List Bool → Nat
  | [] => 0
  | false :: tail => unorderedTriples tail
  | true :: tail => unorderedPairs tail + unorderedTriples tail

/-- A subtraction-free form of six times the unordered triple count equaling
the third falling factorial of the positive count. -/
theorem sixTriples_fallingFactorial (flags : List Bool) :
    6 * unorderedTriples flags + 3 * (positives flags * positives flags) =
      positives flags * (positives flags * positives flags) + 2 * positives flags := by
  induction flags with
  | nil => rfl
  | cons head tail ih =>
    cases head
    · exact ih
    · have hpair := twicePairs_add_diagonal tail
      simp only [positives, unorderedTriples, Nat.add_mul, Nat.mul_add, Nat.one_mul, Nat.mul_one]
      omega

end MobilityTripleCount
