import Lean

namespace ShedReadiness

theorem net_equals_gain_minus_loss (old new stay gain loss : Int)
    (a : old=stay+loss) (b : new=stay+gain) :
    new-old=gain-loss := by omega

theorem gross_switch_bounds_signed_net (gain loss : Int)
    (g : 0≤gain) (l : 0≤loss) :
    -(gain+loss)≤gain-loss ∧ gain-loss≤gain+loss := by omega

theorem both_ready_marginal_bound
    (stay onlyOld onlyNew neither : Int)
    (a : 0≤onlyOld) (b : 0≤onlyNew) (c : 0≤neither) :
    (stay+onlyOld)+(stay+onlyNew)-(stay+onlyOld+onlyNew+neither)≤stay ∧
    stay≤stay+onlyOld ∧ stay≤stay+onlyNew := by omega

theorem summing_transition_measure_keeps_bounds
    (n v low high total lsum hsum : Int)
    (hn : 0≤n) (lo : low≤v) (hi : v≤high)
    (a : lsum≤total) (b : total≤hsum) :
    lsum+n*low≤total+n*v ∧ total+n*v≤hsum+n*high := by
  have x := Int.mul_le_mul_of_nonneg_left lo hn
  have y := Int.mul_le_mul_of_nonneg_left hi hn
  omega

theorem zero_net_does_not_exclude_churn :
    ∃ gain loss : Int, gain-loss=0 ∧ gain+loss>0 := by
  exact ⟨1, 1, by decide, by decide⟩

end ShedReadiness
