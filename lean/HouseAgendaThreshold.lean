import Std

/-! Local arithmetic on a held petition and held ordinary Aye/No tallies.
Thresholds, quorum, participation categories and reported counts are
inputs. These are not legal interpretations or causal vote predictions. -/
namespace HouseAgendaThreshold

abbrev Reaches (threshold total : Nat) : Prop := threshold ≤ total
abbrev PivotalAddition (threshold other : Nat) : Prop :=
  ¬ Reaches threshold other ∧ Reaches threshold (other + 1)

theorem one_signature (threshold other : Nat) :
    PivotalAddition threshold other ↔ other + 1 = threshold := by
  unfold PivotalAddition Reaches
  omega

def petitionThreshold : Nat := 218
def strictMajorityOf (seated : Nat) : Nat := seated / 2 + 1

theorem petition_not_seated :
    strictMajorityOf 433 = 217 ∧ petitionThreshold = 218 ∧
    ¬ Reaches petitionThreshold 217 ∧ PivotalAddition petitionThreshold 217 := by decide

abbrev Majority (yes no : Nat) : Prop := yes > no
abbrev Suspension (yes no : Nat) : Prop := 0 < yes + no ∧ 2 * (yes + no) ≤ 3 * yes

theorem suspension_exact (yes no : Nat) :
    Suspension yes no ↔ yes ≥ 2 * no ∧ 0 < yes + no := by
  unfold Suspension
  omega

inductive Slot where
  | aye | nay | absent
  deriving DecidableEq

/-- Recompute only the designated ordinary slot. No new quorum,
    participation, or procedural assumptions are inferred. -/
def insert (othersYes othersNo : Nat) (slot : Slot) : Nat × Nat :=
  match slot with
    | .aye => (othersYes + 1, othersNo)
    | .nay => (othersYes, othersNo + 1)
    | .absent => (othersYes, othersNo)

theorem insert_bounds (y n : Nat) (slot : Slot) :
    y ≤ (insert y n slot).1 ∧ (insert y n slot).1 ≤ y + 1 ∧
    n ≤ (insert y n slot).2 ∧ (insert y n slot).2 ≤ n + 1 := by
  cases slot <;> simp [insert]

theorem roll285_majority (slot : Slot) :
    Majority (insert 222 208 slot).1 (insert 222 208 slot).2 := by
  cases slot <;> decide

theorem roll289_suspension (slot : Slot) :
    Suspension (insert 426 1 slot).1 (insert 426 1 slot).2 := by
  cases slot <;> decide

/-- Synthetic comparison at exact two-thirds for Aye; deleting or
changing the same slot instead fails the threshold. -/
theorem suspension_boundary :
    Suspension (insert 1 1 .aye).1 (insert 1 1 .aye).2 ∧
    3 * (insert 1 1 .aye).1 = 2 * ((insert 1 1 .aye).1 + (insert 1 1 .aye).2) ∧
    ¬ Suspension (insert 1 1 .absent).1 (insert 1 1 .absent).2 ∧
    ¬ Suspension (insert 1 1 .nay).1 (insert 1 1 .nay).2 := by decide

/-- Numbers supplied at two different clocks are not interchangeable. -/
theorem calendar_sum : (21 : Nat) + 29 = 50 := by decide

end HouseAgendaThreshold
