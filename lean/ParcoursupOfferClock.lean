import Std
set_option autoImplicit false

namespace ParcoursupOfferClock

theorem offer_cutoff_sharp (acceptedEarly unlisted allEarly : Nat) :
    (∃ extra : Nat, extra ≤ unlisted ∧ allEarly = acceptedEarly + extra)
      ↔ acceptedEarly ≤ allEarly ∧ allEarly ≤ acceptedEarly+unlisted := by
  constructor
  · intro ⟨extra,h,e⟩
    omega
  · intro ⟨lo,hi⟩
    exact ⟨allEarly-acceptedEarly, by omega, by omega⟩

theorem no_duplicate_unknown_mass_across_bins (early late available : Nat)
    (conserved : early+late = available) (nonzero : 0 < available) :
    ¬ (early = available ∧ late = available) := by
  omega

-- Contingency cells: intersection k, A-only left-k, B-only right-k,
-- and neither total-left-right+k.
theorem sharp_phase_origin_overlap (total left right k : Int) :
    (0 ≤ k ∧ 0 ≤ left-k ∧ 0 ≤ right-k ∧ 0 ≤ total-left-right+k)
      ↔ (max 0 (left+right-total) ≤ k ∧ k ≤ min left right) := by
  omega

theorem phase_partition_link (ppLate pcEarly late pc : Nat)
    (shared : late+pcEarly = ppLate+pc) :
    (ppLate : Int) - pcEarly = (late : Int) - pc := by
  omega

theorem local_lower_dominates_pooled_two (n₁ n₂ a₁ a₂ b₁ b₂ : Int) :
    max 0 (a₁+a₂+b₁+b₂-(n₁+n₂)) ≤
      max 0 (a₁+b₁-n₁)+max 0 (a₂+b₂-n₂) := by
  omega

theorem local_upper_no_larger_than_pooled_two (a₁ a₂ b₁ b₂ : Int) :
    min a₁ b₁ + min a₂ b₂ ≤ min (a₁+a₂) (b₁+b₂) := by
  omega

end ParcoursupOfferClock
