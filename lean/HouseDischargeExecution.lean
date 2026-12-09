import Std

/-! Local sequential gate model for stipulated ordinary Rule XV inputs.
Calendar entry, maturity, qualifying notice and designation are supplied,
not proved from documentary records, and the notice offset is a supplied
legislative-day count. Exceptional, waived and end-of-session routes,
quorum changes, legal interpretation and behavioral causation are excluded. -/
namespace HouseDischargeExecution

def threshold : Nat := 218

structure Inputs where
  signatures : Nat
  calendarEntered : Bool
  elapsedLegislativeDays : Nat
  qualifiedNotice : Bool
  designated : Bool
  offset : Nat
  dischargePass : Bool
  specialRulePass : Bool
  billPass : Bool

inductive Outcome where
  | shortSignatures | missingCalendar | immatureCalendar | ineligibleNotice
  | missingDesignation | outsideNoticeWindow | dischargeFailed
  | specialRuleFailed | billFailed | completed
  deriving DecidableEq

def evaluate (x : Inputs) : Outcome :=
  if x.signatures < threshold then .shortSignatures
  else if !x.calendarEntered then .missingCalendar
  else if x.elapsedLegislativeDays < 7 then .immatureCalendar
  else if !x.qualifiedNotice then .ineligibleNotice
  else if !x.designated then .missingDesignation
  else if x.offset < 1 ∨ 2 < x.offset then .outsideNoticeWindow
  else if !x.dischargePass then .dischargeFailed
  else if !x.specialRulePass then .specialRuleFailed
  else if !x.billPass then .billFailed
  else .completed

abbrev Ready (x : Inputs) : Prop :=
  threshold ≤ x.signatures ∧ x.calendarEntered = true ∧
    7 ≤ x.elapsedLegislativeDays ∧ x.qualifiedNotice = true ∧
    x.designated = true ∧ 1 ≤ x.offset ∧ x.offset ≤ 2

theorem completed_iff (x : Inputs) :
    evaluate x = .completed ↔
      Ready x ∧ x.dischargePass = true ∧ x.specialRulePass = true ∧ x.billPass = true := by
  simp [evaluate]
  split <;> rename_i sign
  · have notEnough : ¬ threshold ≤ x.signatures := by omega
    simp [Ready, notEnough]
  · have enough : threshold ≤ x.signatures := by omega
    split <;> rename_i cal
    · simp_all [Ready]
    · split <;> rename_i days
      · have early : ¬ 7 ≤ x.elapsedLegislativeDays := by omega
        simp_all [Ready] <;> omega
      · have mature : 7 ≤ x.elapsedLegislativeDays := by omega
        split <;> rename_i notice
        · simp_all [Ready]
        · split <;> rename_i speaker
          · simp_all [Ready]
          · split <;> rename_i offset
            · have notWindow : ¬ (1 ≤ x.offset ∧ x.offset ≤ 2) := by omega
              simp_all [Ready, notWindow] <;> omega
            · have minDay : 1 ≤ x.offset := by omega
              have maxDay : x.offset ≤ 2 := by omega
              cases hd : x.dischargePass <;> cases hr : x.specialRulePass <;>
                cases hb : x.billPass <;> simp_all [Ready]

theorem preflight_stops (x : Inputs) (h : x.signatures < threshold) :
    evaluate x = .shortSignatures := by simp [evaluate, h]

theorem offset_stops (x : Inputs) (sign : threshold ≤ x.signatures)
    (cal : x.calendarEntered = true) (mature : 7 ≤ x.elapsedLegislativeDays)
    (notice : x.qualifiedNotice = true) (speaker : x.designated = true)
    (outside : x.offset < 1 ∨ 2 < x.offset) :
    evaluate x = .outsideNoticeWindow := by
  have signed : ¬ x.signatures < threshold := by omega
  have days : ¬ x.elapsedLegislativeDays < 7 := by omega
  have outside' : x.offset = 0 ∨ 2 < x.offset := by omega
  simp [evaluate, signed, cal, days, notice, speaker, outside']

/-- Passing a later held vote never repairs a prior failed vote.
    With the calendar and notice satisfied, failures have distinct tags. -/
theorem failed_votes (x : Inputs) (ready : Ready x) :
    (x.dischargePass = false → evaluate x = .dischargeFailed) ∧
    (x.dischargePass = true → x.specialRulePass = false →
      evaluate x = .specialRuleFailed) ∧
    (x.dischargePass = true → x.specialRulePass = true → x.billPass = false →
      evaluate x = .billFailed) := by
  rcases ready with ⟨sign, cal, mat, notice, speaker, low, high⟩
  have signed : ¬ x.signatures < threshold := by omega
  have days : ¬ x.elapsedLegislativeDays < 7 := by omega
  have window : ¬ (x.offset = 0 ∨ 2 < x.offset) := by omega
  constructor
  · intro no
    simp [evaluate, signed, cal, days, notice, speaker, window, high, no]
  · constructor
    · intro yes no
      simp [evaluate, signed, cal, days, notice, speaker, window, high, yes, no]
    · intro yes ok no
      simp [evaluate, signed, cal, days, notice, speaker, window, high, yes, ok, no]

abbrev Majority (yea nay : Nat) : Prop := nay < yea

theorem tied_fails (votes : Nat) : ¬ Majority votes votes := Nat.lt_irrefl _

/-- Deletion is Yea minus one; flipping is Yea minus one and Nay plus
one. The all-else-held assumption includes quorum. -/
theorem held_yea_robust (yea nay : Nat) (gap : nay + 2 < yea) :
    Majority yea nay ∧ Majority (yea - 1) nay ∧ Majority (yea - 1) (nay + 1) := by
  unfold Majority
  omega

def ordinaryWitness : Inputs := ⟨218, true, 7, true, true, 1, true, true, true⟩

theorem signature_edge :
    evaluate ordinaryWitness = .completed ∧
      evaluate { ordinaryWitness with signatures := 217 } = .shortSignatures := by decide

theorem three_tallies :
    (Majority 222 200 ∧ Majority 221 200 ∧ Majority 221 201) ∧
    (Majority 232 194 ∧ Majority 231 194 ∧ Majority 231 195) ∧
    (Majority 231 195 ∧ Majority 230 195 ∧ Majority 230 196) := by decide

end HouseDischargeExecution
