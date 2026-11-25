import Std.Tactic

namespace AuditExitJointDemand

abbrev Vacancies := Bool × Bool

/-- A resident may refuse to participate; otherwise try the ranked places. -/
def forward (apply : Bool) (s : Vacancies) : Vacancies :=
  if !apply then s else if s.1 then (false, s.2) else (false, false)

def reverse (apply : Bool) (s : Vacancies) : Vacancies :=
  if !apply then s else if s.2 then (s.1, false) else (false, false)

def onlyB (apply : Bool) (s : Vacancies) : Vacancies :=
  (s.1 && !apply, s.2)

def count (b : Bool) : Int := if b then 1 else 0

def filled (s : Vacancies) : Int := 2 - count s.1 - count s.2

theorem flexible_first_identity (a b c : Bool) :
    filled (onlyB c (reverse b (forward a (true, true)))) = count b + count (a || c) := by
  cases a <;> cases b <;> cases c <;> decide

theorem restricted_first_identity (a b c : Bool) :
    filled (reverse b (forward a (onlyB c (true, true)))) =
      count a + count b + count c - count (a && b && c) := by
  cases a <;> cases b <;> cases c <;> decide

/-- Feasible overlap of two indicators with equal marginal q/d.
    The third indicator can always be drawn independently at q/d. -/
def Overlap (q c d : Int) : Prop := 0 ≤ c ∧ c ≤ q ∧ 2 * q - d ≤ c

theorem overlap_iff_joint_atoms (q c d : Int) :
    Overlap q c d ↔
      ∃ both leftOnly rightOnly neither : Int,
        0 ≤ both ∧ 0 ≤ leftOnly ∧ 0 ≤ rightOnly ∧ 0 ≤ neither ∧
        both + leftOnly = q ∧ both + rightOnly = q ∧
        both + leftOnly + rightOnly + neither = d ∧ both = c := by
  unfold Overlap
  constructor
  · intro h
    exact ⟨c, q-c, q-c, d-2*q+c, by omega⟩
  · rintro ⟨both, l, r, none, h⟩
    omega

/-- The receipt-loss contrast is (14/31) times expected moves.
    Comparing to gain 4/5 gives the following scaled test. -/
def Deters (moves d : Int) : Prop := 62 * d < 35 * moves

theorem move_bounds (q c d : Int) (h : Overlap q c d) :
    2 * q ≤ 3 * q - c ∧ 3 * q - c ≤ 3 * q ∧ 3 * q - c ≤ q + d := by
  unfold Overlap at h
  omega

theorem possible_deterrence (q d : Int) (_hp : 0 < d) (hq : 0 ≤ q) (hqd : q ≤ d) :
    (∃ c : Int, Overlap q c d ∧ Deters (3*q-c) d) ↔ 27*d < 35*q := by
  constructor
  · rintro ⟨c, h, hd⟩
    have hb := (move_bounds q c d h).2.2
    unfold Deters at hd
    omega
  · intro h
    have hq2 : d < 2*q := by omega
    exact ⟨2*q-d, by unfold Overlap; omega, by unfold Deters; omega⟩

theorem guaranteed_deterrence (q d : Int) (hq : 0 ≤ q) (hqd : q ≤ d) :
    (∀ c : Int, Overlap q c d → Deters (3*q-c) d) ↔ 31*d < 35*q := by
  constructor
  · intro h
    have hh := h q (by unfold Overlap; omega)
    unfold Deters at hh
    omega
  · intro h c hc
    have hb := (move_bounds q c d hc).1
    unfold Deters
    omega

end AuditExitJointDemand
