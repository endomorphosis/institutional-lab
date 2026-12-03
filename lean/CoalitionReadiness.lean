import Std

/-! Integer masses over three labeled readiness indicators. Dividing all
masses by a positive total gives the corresponding rational distribution.
This formalizes counting, not security behavior or regime outcomes. -/
namespace CoalitionReadiness

structure Mass where
  noneReady : Nat
  onlyA : Nat
  onlyB : Nat
  onlyC : Nat
  pairAB : Nat
  pairAC : Nat
  pairBC : Nat
  allReady : Nat

def joint (m : Mass) : Nat := m.pairAB + m.pairAC + m.pairBC + m.allReady
def total (m : Mass) : Nat := m.noneReady + m.onlyA + m.onlyB + m.onlyC + joint m
def readyA (m : Mass) : Nat := m.onlyA + m.pairAB + m.pairAC + m.allReady
def readyB (m : Mass) : Nat := m.onlyB + m.pairAB + m.pairBC + m.allReady
def readyC (m : Mass) : Nat := m.onlyC + m.pairAC + m.pairBC + m.allReady

/-- At least two ready actors use at least two incidences; outside that
event there is at most one, and inside it there are at most three. -/
theorem incidence_bounds (m : Mass) :
    2 * joint m ≤ readyA m + readyB m + readyC m ∧
    readyA m + readyB m + readyC m ≤ total m + 2 * joint m := by
  simp only [joint, total, readyA, readyB, readyC]
  omega

/-- Equal individual rates of two thirds bound joint readiness between one
half and one, without assuming independence. -/
theorem two_thirds_bounds (m : Mass)
    (a : 3 * readyA m = 2 * total m)
    (b : 3 * readyB m = 2 * total m)
    (c : 3 * readyC m = 2 * total m) :
    total m ≤ 2 * joint m ∧ joint m ≤ total m := by
  obtain ⟨_, upper⟩ := incidence_bounds m
  constructor
  · omega
  · unfold total
    omega

/-- For every positive integer scale, both endpoints are attainable with
the same total and the same three individual masses. -/
theorem sharp_endpoints (k : Nat) :
    ∃ low high : Mass,
      total low = 6 * k ∧ total high = 6 * k ∧
      readyA low = 4 * k ∧ readyB low = 4 * k ∧ readyC low = 4 * k ∧
      readyA high = 4 * k ∧ readyB high = 4 * k ∧ readyC high = 4 * k ∧
      joint low = 3 * k ∧ joint high = 6 * k := by
  refine ⟨⟨0, k, k, k, 0, 0, 0, 3*k⟩, ⟨0, 0, 0, 0, 2*k, 2*k, 2*k, 0⟩, ?_⟩
  simp only [total, joint, readyA, readyB, readyC]
  omega

/-- Conditional on the office loss occurring exactly on readiness, the
fixture's three-unit gain and four-unit loss favor restraint strictly
above the three-quarter threshold. A zero gap is not strict restraint. -/
theorem strict_restraint_cutoff (m : Mass) :
    3 * total m < 4 * joint m ↔ 0 < (4 * joint m : Int) - 3 * total m := by
  omega

/-- If selected removals only come from readiness masks, readiness at
or below the threshold rules out strict restraint under any selection. -/
theorem no_strict_restraint_below_readiness_cutoff (m : Mass) (selected : Nat)
    (subset : selected ≤ joint m) (cutoff : 4 * joint m ≤ 3 * total m) :
    0 ≤ (3 * total m : Int) - 4 * selected := by
  omega

end CoalitionReadiness
