import Std
set_option autoImplicit false

namespace FdicResolutionClock

structure Candidate where
  weight : Nat
  excluded : Bool
  immediate : Bool

def actual (rows : List Candidate) : Nat :=
  (rows.map fun r => if r.immediate then r.weight else 0).sum

def upper (rows : List Candidate) : Nat :=
  (rows.map fun r => if r.excluded then 0 else r.weight).sum

theorem immediate_mass_le_upper (rows : List Candidate)
    (compatible : ∀ r ∈ rows, r.immediate = true → r.excluded = false) :
    actual rows ≤ upper rows := by
  induction rows with
  | nil => simp [actual, upper]
  | cons r rs ih =>
    have h := ih (fun q hq => compatible q (List.mem_cons_of_mem r hq))
    have hr := compatible r (by simp)
    simp only [actual, upper, List.map_cons, List.sum_cons] at *
    cases hi : r.immediate <;> cases he : r.excluded <;> simp [hi, he] at *
    all_goals omega

theorem complement_upper (total bridge immediate : Nat)
    (h : immediate+bridge ≤ total) :
    immediate ≤ total-bridge := by omega

theorem upper_attainable_from_exclusions_only (total bridge : Nat)
    (hb : bridge ≤ total) :
    total-bridge+bridge = total := by omega

theorem separate_clocks (failure bridge privateAgreement : Int)
    (hb : failure ≤ bridge) (hp : bridge < privateAgreement) :
    0 < privateAgreement-failure ∧
        privateAgreement-failure = (bridge-failure)+(privateAgreement-bridge) := by omega

theorem two_bank_weight_exclusion :
    (175378000 : Nat)+88612911 = 263990911 ∧
    440610038-263990911 = 176619127 ∧
    (2 : Nat)*176619127 < 440610038 := by decide

end FdicResolutionClock
