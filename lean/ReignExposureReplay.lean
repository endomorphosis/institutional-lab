import Std

namespace ReignExposureReplay

/-- Every observation carries a lower, actual and upper discounted cost
in a common scale. Componentwise completion bounds survive aggregation. -/
theorem completion_sum_bounds (rows : List (Int × Int × Int))
    (valid : ∀ r ∈ rows, r.1 ≤ r.2.1 ∧ r.2.1 ≤ r.2.2) :
    (rows.map (fun r => r.1)).sum ≤ (rows.map (fun r => r.2.1)).sum ∧
    (rows.map (fun r => r.2.1)).sum ≤ (rows.map (fun r => r.2.2)).sum := by
  induction rows with
  | nil => simp
  | cons r rs ih =>
    have head := valid r (by simp)
    have tail := ih (by intro x hx; exact valid x (by simp [hx]))
    simp only [List.map_cons, List.sum_cons]
    exact ⟨Int.add_le_add head.1 tail.1, Int.add_le_add head.2 tail.2⟩

/-- Separated loss intervals imply opposite strict choices for every
completion, without linking the data-generating process to the model. -/
theorem separated_choice (actual actualUpper gain pluginLower plugin : Int)
    (ha : actual ≤ actualUpper) (hg : actualUpper < gain ∧ gain < pluginLower)
    (hp : pluginLower ≤ plugin) :
    actual < gain ∧ gain < plugin :=
  ⟨Int.lt_of_le_of_lt ha hg.1, Int.lt_of_lt_of_le hg.2 hp⟩

end ReignExposureReplay
