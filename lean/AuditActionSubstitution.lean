import Lean

namespace AuditActionSubstitution

/-- Probabilities of charging each signal are x/d, y/d, z/d. -/
def valid (d x y z : Int) : Prop :=
  0 < d ∧ 0 ≤ x ∧ x ≤ d ∧ 0 ≤ y ∧ y ≤ d ∧ 0 ≤ z ∧ z ≤ d

/-- The compliant charge rate is this mass divided by 10*d. -/
def falseMass (x y z : Int) : Int := 8*x + y + z

/-- Both margins are in units of payoff times 10*d. -/
def visible (d x y : Int) : Int := 30*d + 60*x - 60*y
def quiet (d x z : Int) : Int := 15*d + 25*x - 25*z
def worst (d x y z : Int) : Int := max (visible d x y) (quiet d x z)

theorem ordinaryDominated {d x y z : Int} (h : valid d x y z) :
    valid d 0 y z ∧ falseMass 0 y z ≤ falseMass x y z ∧
    visible d 0 y ≤ visible d x y ∧ quiet d 0 z ≤ quiet d x z := by
  simp only [valid, falseMass, visible, quiet] at *
  omega

theorem weakBudgetNecessary {d x y z : Int} (h : valid d x y z)
    (ha : visible d x y ≤ 0) (hb : quiet d x z ≤ 0) :
    11*d ≤ 10 * falseMass x y z := by
  simp only [valid, falseMass, visible, quiet] at *
  omega

theorem strictBudgetNecessary {d x y z : Int} (h : valid d x y z)
    (ha : visible d x y < 0) (hb : quiet d x z < 0) :
    11*d < 10 * falseMass x y z := by
  simp only [valid, falseMass, visible, quiet] at *
  omega

theorem weakBudgetAttained :
    valid 10 0 5 6 ∧ falseMass 0 5 6 = 11 ∧ visible 10 0 5 = 0 ∧ quiet 10 0 6 = 0 := by
  unfold valid
  decide

/-- Any rational cap strictly above 11% admits strict deterrence after
    refining the charge-denominator grid. The input cap is b/(10*d). -/
theorem strictBudgetSufficient {d b : Int} (hd : 0 < d) (above : 11*d < 10*b) :
    ∃ y z : Int, valid (20*d) 0 y z ∧ falseMass 0 y z ≤ 20*b ∧
      visible (20*d) 0 y < 0 ∧ quiet (20*d) 0 z < 0 := by
  refine ⟨10*d + min (10*b - 11*d) d, 12*d + min (10*b - 11*d) d, ?_⟩
  simp only [valid, falseMass, visible, quiet]
  omega

/-- A weighted average of the two payoffs is an exact lower certificate. -/
theorem worstLowerAt15 {d x y z : Int} (h : valid d x y z)
    (cap : 2 * falseMass x y z ≤ 3*d) :
    -120*d ≤ 17 * worst d x y z := by
  simp only [valid, falseMass, worst, visible, quiet] at *
  omega

theorem worstAttainedAt15 :
    valid 34 0 21 30 ∧ 2 * falseMass 0 21 30 = 3*34 ∧
      visible 34 0 21 = -240 ∧ quiet 34 0 30 = -240 ∧ worst 34 0 21 30 = -240 := by
  unfold valid
  decide

/-- Equal exogenous weights give a different optimum from the strategic actor's maximum. -/
theorem meanLowerAt15 {d x y z : Int} (h : valid d x y z)
    (cap : 2 * falseMass x y z ≤ 3*d) :
    -55*d ≤ 2 * (visible d x y + quiet d x z) := by
  simp only [valid, falseMass, visible, quiet] at *
  omega

theorem meanAttainedWithSubstitution :
    valid 2 0 2 1 ∧ 2 * falseMass 0 2 1 = 3*2 ∧
      visible 2 0 2 = -60 ∧ quiet 2 0 1 = 5 := by
  unfold valid
  decide

theorem deterministicBudgetNecessary {d x y z : Int} (_h : valid d x y z)
    (_hx : x = 0 ∨ x = d) (hy : y = 0 ∨ y = d) (hz : z = 0 ∨ z = d)
    (ha : visible d x y < 0) (hb : quiet d x z < 0) :
    2*d ≤ falseMass x y z := by
  simp only [valid, falseMass, visible, quiet] at *
  omega

theorem deterministicBudgetAttained :
    valid 1 0 1 1 ∧ falseMass 0 1 1 = 2 ∧ visible 1 0 1 < 0 ∧ quiet 1 0 1 < 0 := by
  unfold valid
  decide

end AuditActionSubstitution
