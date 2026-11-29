import Std

namespace SuccessorPolityWeight

/-- The cutoff is per accession: deleting a polity removes its exposure
count from the gain benchmark as well as its modeled loss. -/
theorem omission_positive_iff (pooledLoss omittedLoss pooledN omittedN gain : Int) :
    (pooledN - omittedN) * gain < pooledLoss - omittedLoss ↔
      omittedLoss - omittedN * gain < pooledLoss - pooledN * gain := by
  rw [Int.sub_mul]
  omega

/-- Weights and margins are scaled integers with a common positive scale. -/
def weightedMargin : List (Int × Int) → Int
  | [] => 0
  | (w, m) :: rest => w * m + weightedMargin rest

theorem nonnegative_weighted_margin (rows : List (Int × Int))
    (positive : ∀ row ∈ rows, 0 ≤ row.1 ∧ 0 ≤ row.2) :
    0 ≤ weightedMargin rows := by
  induction rows with
  | nil => simp [weightedMargin]
  | cons head rest ih =>
    have h := positive head (by simp)
    have hr : ∀ row ∈ rest, 0 ≤ row.1 ∧ 0 ≤ row.2 := by
      intro row hm
      exact positive row (List.mem_cons_of_mem _ hm)
    have hp := Int.mul_nonneg h.1 h.2
    have ht := ih hr
    cases head
    simp_all [weightedMargin, Int.add_nonneg]

end SuccessorPolityWeight
