import Lean

namespace ArchigosScoreCoarsening

theorem merge_errors (a b ya yb : Int) :
    (a+b)-(ya+yb)=(a-ya)+(b-yb) := by omega

theorem merge_squared_error (x y : Int) :
    (x+y)*(x+y)=x*x+y*y+2*(x*y) := by
  simp only [Int.add_mul, Int.mul_add, Int.mul_comm y x]
  omega

theorem onehot_squared_form (p : Int) :
    (p-1)*(p-1)=p*p-2*p+1 := by
  simp only [Int.sub_mul, Int.mul_sub, Int.mul_one, Int.one_mul]
  omega

theorem shared_path_within_component_relaxation
    (a b c d al bl cl dl au bu cu du : Int)
    (ha : al≤a ∧ a≤au) (hb : bl≤b ∧ b≤bu)
    (hc : cl≤c ∧ c≤cu) (hd : dl≤d ∧ d≤du) :
    al+bl+cl+dl≤a+b+c+d ∧ a+b+c+d≤au+bu+cu+du := by omega

theorem coarsening_can_reverse_squared_order :
    ((2-4 : Int)*(2-4)+0*0+2*2) < ((1-4)*(1-4)+3*3+0*0)
    ∧ ((1+3-4 : Int)*(1+3-4)+0*0) < ((2+0-4)*(2+0-4)+2*2) := by decide

end ArchigosScoreCoarsening
