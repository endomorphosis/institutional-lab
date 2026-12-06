import Std

/-! Conditional arithmetic for a model of a fixed ten-percent recall
threshold and a fixed count of accepted and rejected signatures. -/
namespace UKRecallSigning

def minimumValid (eligible : Nat) : Nat := (eligible + 9) / 10

theorem minimum_valid_iff (eligible valid : Nat) :
    minimumValid eligible ≤ valid ↔ eligible ≤ 10*valid := by
  unfold minimumValid
  omega

/-- Distinguish the printed floor, the model's qualifying threshold,
and the reported count of valid signatures. -/
theorem wellingborough_integer_boundary :
    minimumValid 79402 = 7941 ∧
    ¬ minimumValid 79402 ≤ 7940 ∧ minimumValid 79402 ≤ 10505 := by
  unfold minimumValid
  decide

def postalLower (postal rejected : Int) : Int := max 0 (postal-rejected)
def postalUpper (postal valid : Int) : Int := min postal valid

/-- Existential certificate for each integer postal-final count x:
the remaining cells are postal rejected, in-person valid and
in-person rejected. The result uses one fixed common count envelope. -/
theorem postal_attainable_iff (postal rejected valid x : Int) :
    (∃ postalRejected inPersonValid inPersonRejected : Int,
      0 ≤ x ∧ 0 ≤ postalRejected ∧ 0 ≤ inPersonValid ∧ 0 ≤ inPersonRejected ∧
      x + postalRejected = postal ∧ x + inPersonValid = valid ∧
      postalRejected + inPersonRejected = rejected) ↔
      postalLower postal rejected ≤ x ∧ x ≤ postalUpper postal valid := by
  unfold postalLower postalUpper
  constructor
  · rintro ⟨pr, iv, ir, hx, hp, hv, hr, hP, hV, hR⟩
    omega
  · rintro ⟨lo, hi⟩
    exact ⟨postal-x, valid-x, rejected-postal+x,
      by omega, by omega, by omega, by omega, by omega, by omega, by omega⟩

/-- If the joint total reaches the threshold, but even the largest
possible count in either channel does not, removing either channel
fails under this fixed-envelope counterfactual. -/
theorem two_channels_under_fixed_deletion (postal rejected valid threshold x : Int)
    (attainable : postalLower postal rejected ≤ x ∧ x ≤ postalUpper postal valid)
    (totalQualifies : threshold ≤ valid)
    (postalCannot : postalUpper postal valid < threshold)
    (inPersonCannot : valid - postalLower postal rejected < threshold) :
    threshold ≤ x + (valid-x) ∧ x < threshold ∧ valid-x < threshold := by
  omega

/-- If up to 121 signatures could be affected by the register correction
and the starting excess is 3795 at the corrected threshold, the model
retains a margin between 3674 and 3795. Not a finding that any were lost. -/
theorem rutherglen_correction_boundary (lost : Int) (lo : 0 ≤ lost) (hi : lost ≤ 121) :
    minimumValid (81123 - 121) = 8101 ∧
    3674 ≤ (11896 : Int) - lost - 8101 ∧ (11896 : Int) - lost - 8101 ≤ 3795 := by
  constructor
  · unfold minimumValid
    decide
  · omega

end UKRecallSigning
