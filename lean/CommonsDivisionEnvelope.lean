import Std

/-! Local arithmetic on signed Aye-minus-No ordinary recorded margins.
An untracked contribution is held fixed. The model neither assigns
actual vote counterfactuals nor prescribes how any division tie is resolved. -/
namespace CommonsDivisionEnvelope

abbrev InEnvelope (k : Nat) (x : Int) : Prop := -(k : Int) ≤ x ∧ x ≤ (k : Int)

def delete (margin old : Int) : Int := margin - old

def replace (margin old new : Int) : Int := margin - old + new

theorem deletion_envelope (margin old : Int) (k : Nat) (before : InEnvelope k old) :
    InEnvelope k (delete margin old - margin) := by
  unfold InEnvelope delete at *
  omega

theorem replacement_envelope (margin old new : Int) (k : Nat)
    (before : InEnvelope k old) (after : InEnvelope k new) :
    -(2 * (k : Int)) ≤ replace margin old new - margin ∧
      replace margin old new - margin ≤ 2 * (k : Int) := by
  unfold InEnvelope replace at *
  omega

/-- Both directions are strict; equality at the radius is not certified. -/
theorem deletion_keeps_sign (margin old : Int) (k : Nat) (before : InEnvelope k old) :
    ((k : Int) < margin → 0 < delete margin old) ∧
      (margin < -(k : Int) → delete margin old < 0) := by
  have bound := deletion_envelope margin old k before
  unfold InEnvelope at bound
  constructor <;> intro outside <;> omega

theorem replacement_keeps_sign (margin old new : Int) (k : Nat)
    (before : InEnvelope k old) (after : InEnvelope k new) :
    (2 * (k : Int) < margin → 0 < replace margin old new) ∧
      (margin < -(2 * (k : Int)) → replace margin old new < 0) := by
  have bound := replacement_envelope margin old new k before after
  constructor <;> intro outside <;> omega

/-- The deletion and replacement bounds are attained at extreme
contributions for any fixed margin. This is an arithmetic possibility
under the envelope, not a reconstruction of actual participants. -/
theorem sharp_extremes (margin : Int) (k : Nat) :
    delete margin (k : Int) = margin - (k : Int) ∧
      delete margin (-(k : Int)) = margin + (k : Int) ∧
      replace margin (k : Int) (-(k : Int)) = margin - 2 * (k : Int) ∧
      replace margin (-(k : Int)) (k : Int) = margin + 2 * (k : Int) := by
  unfold delete replace
  omega

theorem tie_and_flip :
    InEnvelope 3 3 ∧ InEnvelope 3 (-3) ∧
      replace 6 3 (-3) = 0 ∧ replace 5 3 (-3) = -1 ∧ replace (-5) (-3) 3 = 1 := by
  decide

/-- Supplied magnitudes for the five modeled divisions. -/
def recordedMargins : List Int := [90, 88, 88, 82, 86]

theorem margins_exceed_six :
    recordedMargins.all (fun margin => decide (6 < margin)) = true := by
  decide

theorem recorded_case_sign (margin old new : Int) (listed : margin ∈ recordedMargins)
    (before : InEnvelope 3 old) (after : InEnvelope 3 new) :
    0 < delete margin old ∧ 0 < replace margin old new := by
  have outside : 6 < margin :=
    of_decide_eq_true ((List.all_eq_true.mp margins_exceed_six) margin listed)
  have outsideDelete : (3 : Int) < margin := by omega
  exact ⟨(deletion_keeps_sign margin old 3 before).1 outsideDelete,
    (replacement_keeps_sign margin old new 3 before after).1 outside⟩

end CommonsDivisionEnvelope
