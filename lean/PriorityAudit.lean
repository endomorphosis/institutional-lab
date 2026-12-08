import Lean

namespace PriorityAudit

def forcedTotal (m : Int) : Int := 8*m - 128
def holdTotal (m : Int) : Int := 8*m - 140

def fits (low high m : Int) : Prop := low ≤ m ∧ m ≤ 28-high

theorem audit_counts_sharp (low high m : Int) :
    fits low high m ↔
      ∃ unseenLow unseenHigh : Int, 0 ≤ unseenLow ∧ 0 ≤ unseenHigh ∧
        low+unseenLow=m ∧ high+unseenHigh=28-m := by
  constructor
  · intro hm
    unfold fits at hm
    exact ⟨m-low, 28-m-high, by omega, by omega, by omega, by omega⟩
  · rintro ⟨u,v,hu,hv,he,hf⟩
    unfold fits
    omega

theorem optional_rationality_same_integer_cutoff (m : Int) :
    (holdTotal m ≤ 0 ↔ m ≤ 17) ∧ (holdTotal m < 0 ↔ m ≤ 17) := by
  unfold holdTotal
  omega

theorem exact_forced_sign (m : Int) :
    (forcedTotal m < 0 ↔ m < 16) ∧ (forcedTotal m = 0 ↔ m = 16) ∧
      (0 < forcedTotal m ↔ 16 < m) := by
  unfold forcedTotal
  omega

theorem extreme_payoffs (lo hi m : Int) (hl : lo ≤ m) (hh : m ≤ hi) :
    forcedTotal lo ≤ forcedTotal m ∧ forcedTotal m ≤ forcedTotal hi := by
  unfold forcedTotal
  omega

theorem incomplete_audit_can_leave_tie_and_gain (k : Int)
    (h0 : 0 ≤ k) (h27 : k ≤ 27) :
    ∃ low high : Int, 0 ≤ low ∧ 0 ≤ high ∧ low+high=k ∧
        fits low high 16 ∧ fits low high 17 ∧
        holdTotal 16 < 0 ∧ holdTotal 17 < 0 := by
  by_cases hk : k ≤ 16
  · exact ⟨k,0,h0,by omega,by omega,by unfold fits; omega,
             by unfold fits; omega,by decide,by decide⟩
  · exact ⟨16,k-16,by omega,by omega,by omega,by unfold fits; omega,
             by unfold fits; omega,by decide,by decide⟩

theorem complete_audit_identifies (low high m : Int)
    (cover : low+high=28) (matchCounts : fits low high m) : m=low := by
  unfold fits at matchCounts
  omega

end PriorityAudit
