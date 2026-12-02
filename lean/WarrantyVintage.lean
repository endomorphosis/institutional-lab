import FoiaClosure

namespace WarrantyVintage

/-- If both status buckets can hold the entire vintage, the same margins
allow a zero share or a full share of resolved assets in that vintage. -/
theorem full_range_iff (total vintage resolved : Int) (hv : 0 ≤ vintage) :
    (FoiaClosure.Feasible total vintage resolved 0 ∧
      FoiaClosure.Feasible total vintage resolved vintage) ↔
      vintage ≤ resolved ∧ vintage ≤ total - resolved := by
  unfold FoiaClosure.Feasible
  omega

/-- Fixed, equal positive vintage sizes are enough to compare overlap counts.
Under the stated capacities and no linkage restriction across the reports,
both strict rankings of those vintage shares fit the same margins. -/
theorem both_vintage_orders (n₂ n₃ vintage r₂ r₃ : Int)
    (positive : 0 < vintage)
    (in₂ : vintage ≤ r₂) (out₂ : vintage ≤ n₂ - r₂)
    (in₃ : vintage ≤ r₃) (out₃ : vintage ≤ n₃ - r₃) :
    (∃ x₂ x₃, FoiaClosure.Feasible n₂ vintage r₂ x₂ ∧
      FoiaClosure.Feasible n₃ vintage r₃ x₃ ∧ x₂ < x₃) ∧
    (∃ x₂ x₃, FoiaClosure.Feasible n₂ vintage r₂ x₂ ∧
      FoiaClosure.Feasible n₃ vintage r₃ x₃ ∧ x₃ < x₂) := by
  obtain ⟨zero₂, full₂⟩ := (full_range_iff n₂ vintage r₂ (by omega)).2 ⟨in₂, out₂⟩
  obtain ⟨zero₃, full₃⟩ := (full_range_iff n₃ vintage r₃ (by omega)).2 ⟨in₃, out₃⟩
  exact ⟨⟨0, vintage, zero₂, full₃, positive⟩, ⟨vintage, 0, full₂, zero₃, positive⟩⟩

end WarrantyVintage
