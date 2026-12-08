import Lean

namespace ArchigosExitOnly

theorem swap_weakly_lowers_sum (old chosen replacement : Int)
    (h : replacement ≤ chosen) :
    old+replacement ≤ old+chosen := by omega

theorem denominator_count_keeps_bound (base chosen n lo hi : Int)
    (h1 : lo≤base+chosen) (h2 : base+chosen≤hi) (size : n>0) :
    lo*n ≤ (base+chosen)*n ∧ (base+chosen)*n≤hi*n := by
  exact ⟨Int.mul_le_mul_of_nonneg_right h1 (by omega),
         Int.mul_le_mul_of_nonneg_right h2 (by omega)⟩

theorem added_exit_mean_comparison (total x n : Int) :
    (total+x)*n ≤ total*(n+1) ↔ x*n ≤ total := by
  simp only [Int.add_mul, Int.mul_add, Int.mul_one]
  omega

theorem no_exit_excludes_positive_denominator (fixed selected : Int)
    (h : fixed=0) (k : selected=0) :
    ¬ 0 < fixed+selected := by omega

theorem endpoint_means_need_not_bound_intermediate :
    ((3-4 : Int)*1 < 3*2) ∧ ((3-4 : Int)*3 < (3-4+2)*2) := by decide

end ArchigosExitOnly
