import Std

/-! Local liquidity arithmetic for stipulated clearance schedules. A
credit is available at its inclusive clearance day. These declarations
do not establish FDIC posting dates, claimant-specific eligibility or
receipt, or a causal liquidity effect in the underlying records. -/
namespace FdicDividendDeadline

abbrev Receipt := Nat × Nat

def creditsBy (deadline : Nat) : List Receipt → Nat
  | [] => 0
  | (day, amount) :: rest =>
      (if day ≤ deadline then amount else 0) + creditsBy deadline rest

def availableAt (initial deadline : Nat) (schedule : List Receipt) : Nat :=
  initial + creditsBy deadline schedule

def canFund (initial due deadline : Nat) (schedule : List Receipt) : Prop :=
  due ≤ availableAt initial deadline schedule

def totalDividends (schedule : List Receipt) : Nat :=
  (schedule.map Prod.snd).sum

theorem deadline_monotone (initial earlier later : Nat) (ordered : earlier ≤ later)
    (schedule : List Receipt) :
    availableAt initial earlier schedule ≤ availableAt initial later schedule := by
  induction schedule with
  | nil => simp [availableAt, creditsBy]
  | cons entry rest ih =>
    obtain ⟨day, amount⟩ := entry
    have eligible :
        (if day ≤ earlier then amount else 0) ≤ (if day ≤ later then amount else 0) := by
      by_cases h : day ≤ earlier
      · simp [h, Nat.le_trans h ordered]
      · simp [h]
    simp only [availableAt, creditsBy] at *
    omega

theorem funding_persists (initial due earlier later : Nat) (ordered : earlier ≤ later)
    (schedule : List Receipt) (funded : canFund initial due earlier schedule) :
    canFund initial due later schedule :=
  Nat.le_trans funded (deadline_monotone initial earlier later ordered schedule)

theorem late_head_unchanged (initial deadline creditDay amount : Nat)
    (rest : List Receipt) (late : deadline < creditDay) :
    availableAt initial deadline ((creditDay, amount) :: rest) =
      availableAt initial deadline rest := by
  simp [availableAt, creditsBy, Nat.not_le.mpr late]

theorem all_cleared_total (initial deadline : Nat) (schedule : List Receipt)
    (cleared : ∀ row ∈ schedule, row.1 ≤ deadline) :
    availableAt initial deadline schedule = initial + totalDividends schedule := by
  induction schedule with
  | nil => simp [availableAt, creditsBy, totalDividends]
  | cons entry rest ih =>
    obtain ⟨day, amount⟩ := entry
    have onTime : day ≤ deadline := cleared (day, amount) (by simp)
    have restTime : ∀ row ∈ rest, row.1 ≤ deadline :=
      fun row member => cleared row (List.mem_cons_of_mem _ member)
    have eq := ih restTime
    simp [availableAt, creditsBy, totalDividends, onTime] at *
    omega

theorem matched_terminal (initial deadline : Nat) (early late : List Receipt)
    (same : early.map Prod.snd = late.map Prod.snd)
    (allEarly : ∀ row ∈ early, row.1 ≤ deadline)
    (allLate : ∀ row ∈ late, row.1 ≤ deadline) :
    availableAt initial deadline early = availableAt initial deadline late := by
  rw [all_cleared_total initial deadline early allEarly,
      all_cleared_total initial deadline late allLate]
  unfold totalDividends
  rw [same]

/-- Same single dividend, but only the early schedule funds the invoice
    at the held deadline if opening cash alone is insufficient. -/
theorem one_credit_timing (initial due deadline amount early late : Nat)
    (earlyEnough : early ≤ deadline) (tooLate : deadline < late)
    (short : initial < due) (covers : due ≤ initial + amount) :
    canFund initial due deadline [(early, amount)] ∧
      ¬ canFund initial due deadline [(late, amount)] := by
  simp [canFund, availableAt, creditsBy, earlyEnough, Nat.not_le.mpr tooLate,
    covers, Nat.not_le.mpr short]

/-- The modeled posting schedule uses rounded displayed increments. -/
def posted : List Receipt :=
  [(158, 32936), (382, 16192), (943, 4143), (1301, 8244), (1756, 7207),
   (2091, 2746), (2505, 3450), (3352, 2889), (5165, 688)]

def delayed (lag : Nat) : List Receipt :=
  posted.map fun (day, amount) => (day + lag, amount)

/-- Same rounded dividends, not an observed receipt or the published
    aggregate rate. Changing only the assumed clearance lag moves the
    first increment past the invoice deadline, with equal ending cash. -/
theorem matched_witness :
    availableAt 20000 365 (delayed 0) = 52936 ∧
    availableAt 20000 365 (delayed 208) = 20000 ∧
    availableAt 20000 5373 (delayed 0) = 98495 ∧
    availableAt 20000 5373 (delayed 208) = 98495 ∧
    totalDividends (delayed 0) = 78495 ∧ totalDividends (delayed 208) = 78495 := by
  decide

end FdicDividendDeadline
