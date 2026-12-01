import Std

namespace HouseholdHardship

/-- On one common weighted base, this is the numerator of observed joint
    prevalence minus the independent product, with the total squared below it. -/
theorem joint_gap_identity (neither foodOnly tempOnly both : Int) :
    both * (neither + foodOnly + tempOnly + both) -
      (foodOnly + both) * (tempOnly + both) =
      both * neither - foodOnly * tempOnly := by
  simp only [Int.mul_add, Int.add_mul, Int.mul_comm both tempOnly, Int.mul_comm both foodOnly]
  omega

/-- If rows without a known negative contribute unresolved mass, any
    assignment of that mass lies between the two compatible extremes. -/
theorem missing_joint_bounds (yes possible selected : Int)
    (low : 0 ≤ selected) (high : selected ≤ possible) :
    yes ≤ yes + selected ∧ yes + selected ≤ yes + possible := by
  omega

/-- Assigning all unresolved candidates negative or all positive attains
    the aggregate endpoints, under the stated unrestricted completion rule. -/
theorem completion_witnesses (yes possible : Int) (h : 0 ≤ possible) :
    (∃ x : Int, 0 ≤ x ∧ x ≤ possible ∧ yes + x = yes) ∧
    (∃ x : Int, 0 ≤ x ∧ x ≤ possible ∧ yes + x = yes + possible) := by
  exact ⟨⟨0, by omega, by omega, by omega⟩,
    ⟨possible, h, by omega, rfl⟩⟩

end HouseholdHardship
