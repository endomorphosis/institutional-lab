import Std
namespace ShedPanel

-- Both means are taken over the same target-positive respondents.
def lagCovered (both lagOnly : Nat) : Nat := both + lagOnly
def nowCovered (both nowOnly : Nat) : Nat := both + nowOnly
def targetMass (both lagOnly nowOnly neither : Nat) : Nat :=
  both + lagOnly + nowOnly + neither

theorem capture_gain_iff (both lagOnly nowOnly : Nat) :
    lagCovered both lagOnly < nowCovered both nowOnly ↔ lagOnly < nowOnly := by
  simp [lagCovered, nowCovered]

theorem capture_tie_iff (both lagOnly nowOnly : Nat) :
    lagCovered both lagOnly = nowCovered both nowOnly ↔ lagOnly = nowOnly := by
  simp [lagCovered, nowCovered]

theorem capture_common_denominator (both lagOnly nowOnly total : Nat) (pos : 0 < total) :
    lagCovered both lagOnly * total < nowCovered both nowOnly * total ↔
      lagOnly < nowOnly := by
  constructor
  · intro h
    exact (capture_gain_iff both lagOnly nowOnly).mp
      (Nat.lt_of_mul_lt_mul_right h)
  · intro h
    exact Nat.mul_lt_mul_of_pos_right ((capture_gain_iff both lagOnly nowOnly).mpr h) pos

theorem lag_capture_bounded (both lagOnly nowOnly neither : Nat) :
    lagCovered both lagOnly ≤ targetMass both lagOnly nowOnly neither := by
  unfold lagCovered targetMass; omega

theorem now_capture_bounded (both lagOnly nowOnly neither : Nat) :
    nowCovered both nowOnly ≤ targetMass both lagOnly nowOnly neither := by
  unfold nowCovered targetMass; omega

theorem denominator_inflation (help routed skipped : Nat) :
    help*routed ≤ help*(routed+skipped) :=
  Nat.mul_le_mul_left help (by omega)

theorem denominator_inflation_strict (help routed skipped : Nat)
    (hasHelp : 0 < help) (hasSkips : 0 < skipped) :
    help*routed < help*(routed+skipped) :=
  Nat.mul_lt_mul_of_pos_left (by omega) hasHelp

end ShedPanel
