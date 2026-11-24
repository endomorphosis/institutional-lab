import Std

namespace EligibilityRetention

inductive Action where
  | idle | service | display
  deriving DecidableEq

/-- Cutoffs on a shared eight-value score grid. -/
def passCount (gameable : Bool) : Action → Int
  | .idle => 2
  | .service => 6
  | .display => if gameable then 7 else 2

def costTimesEight (capable : Bool) : Action → Int
  | .idle => 0
  | .service => if capable then 8 else 32
  | .display => 12

def utilityTimesEight (capable gameable eligible : Bool) (rent : Int) (a : Action) : Int :=
  (if eligible then rent * passCount gameable a else 0) - costTimesEight capable a

/-- Idle wins ties against either action, and service wins ties against display. -/
def policy (capable gameable eligible : Bool) (rent : Int) : Action :=
  let u := utilityTimesEight capable gameable eligible rent
  if u .idle < u .service then
    if u .service < u .display then .display else .service
  else
    if u .idle < u .display then .display else .idle

theorem policy_maximizes (capable gameable eligible : Bool) (rent : Int) (a : Action) :
    utilityTimesEight capable gameable eligible rent a ≤
      utilityTimesEight capable gameable eligible rent (policy capable gameable eligible rent) := by
  dsimp only [policy]
  split <;> split <;> cases a <;> omega

theorem ineligible_stays_idle (capable gameable : Bool) (rent : Int) :
    policy capable gameable false rent = .idle := by
  cases capable <;> simp [policy, utilityTimesEight, costTimesEight]

theorem aligned_capable_threshold (r : Int) :
    policy true false true r = (if 2 < r then .service else .idle) := by
  simp only [policy, utilityTimesEight, passCount, costTimesEight, Bool.true_eq,
    Bool.false_eq_true, ↓reduceIte, Int.sub_zero]
  by_cases hr : 2 < r
  · have hs : r * 2 < r * 6 - 8 := by omega
    have hn : ¬r * 6 - 8 < r * 2 - 12 := by omega
    simp [hr, hs, hn]
  · have hs : ¬r * 2 < r * 6 - 8 := by omega
    have hn : ¬r * 2 < r * 2 - 12 := by omega
    simp [hr, hs, hn]

/-- Capable incumbents switch from idle to genuine service to display as the
    private continuation prize rises under the gameable score. -/
theorem gameable_capable_switch (r : Int) :
    policy true true true r =
      (if r ≤ 2 then .idle else if r ≤ 4 then .service else .display) := by
  simp only [policy, utilityTimesEight, passCount, costTimesEight, Bool.true_eq,
    ↓reduceIte, Int.sub_zero]
  by_cases h₂ : r ≤ 2
  · have hs : ¬r * 2 < r * 6 - 8 := by omega
    have hn : ¬r * 2 < r * 7 - 12 := by omega
    simp [h₂, hs, hn]
  · have hs : r * 2 < r * 6 - 8 := by omega
    by_cases h₄ : r ≤ 4
    · have hn : ¬r * 6 - 8 < r * 7 - 12 := by omega
      simp [h₂, h₄, hs, hn]
    · have hg : r * 6 - 8 < r * 7 - 12 := by omega
      simp [h₂, h₄, hs, hg]

end EligibilityRetention
