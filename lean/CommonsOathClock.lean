import Std

/-! Local chronology for two date-only gates. A sitting schedule and
the legal relevance of the gates are stipulated inputs, not verified
against records. An equality on this schedule is not evidence that no
vote was missed, no seat was vacant, or no other function was affected. -/
namespace CommonsOathClock

structure Clock where
  vacancy : Nat
  writMotion : Nat
  poll : Nat
  oath : Nat
  vacancyToMotion : vacancy ≤ writMotion
  motionToPoll : writMotion ≤ poll
  pollToOath : poll ≤ oath

abbrev Selected (c : Clock) (d : Nat) : Prop := c.poll ≤ d
abbrev Chamber (c : Clock) (d : Nat) : Prop := c.oath ≤ d

theorem telescope (c : Clock) :
    (c.writMotion - c.vacancy) + (c.poll - c.writMotion) +
      (c.oath - c.poll) = c.oath - c.vacancy := by
  have a := c.vacancyToMotion
  have b := c.motionToPoll
  have e := c.pollToOath
  omega

theorem chamber_implies_selected (c : Clock) (d : Nat) :
    Chamber c d → Selected c d :=
  Nat.le_trans c.pollToOath

theorem disagreement_window (c : Clock) (d : Nat) :
    (Selected c d ∧ ¬ Chamber c d) ↔ c.poll ≤ d ∧ d < c.oath := by
  simp [Nat.not_le]

theorem proper_gap_iff (c : Clock) :
    (∃ d, Selected c d ∧ ¬ Chamber c d) ↔ c.poll < c.oath := by
  constructor
  · intro ⟨d, picked, notSworn⟩
    change c.poll ≤ d at picked
    change ¬ c.oath ≤ d at notSworn
    omega
  · intro h
    exact ⟨c.poll, Nat.le_refl _, Nat.not_le.mpr h⟩

/-- Poll day is deliberately excluded: date-only data lack within-day
    ordering between the poll and any events in the Chamber. -/
def AgreeAfterPoll (c : Clock) (sittings : List Nat) : Prop :=
  ∀ d ∈ sittings, c.poll < d → (Selected c d ↔ Chamber c d)

def NoIntervening (c : Clock) (sittings : List Nat) : Prop :=
  ∀ d ∈ sittings, c.poll < d → c.oath ≤ d

theorem sitting_agreement (c : Clock) (sittings : List Nat) :
    AgreeAfterPoll c sittings ↔ NoIntervening c sittings := by
  constructor
  · intro agree d member after
    exact (agree d member after).mp (Nat.le_of_lt after)
  · intro noGap d member after
    exact ⟨fun _ => noGap d member after, chamber_implies_selected c d⟩

/-- These are stipulated day offsets from a common calendar origin. -/
def first : Clock := ⟨0, 2, 38, 84, by decide, by decide, by decide⟩
def second : Clock := ⟨7, 7, 38, 84, by decide, by decide, by decide⟩

theorem held_calendar :
    first.oath - first.poll = 46 ∧ second.oath - second.poll = 46 ∧
    first.oath - first.vacancy = 84 ∧ second.oath - second.vacancy = 77 ∧
    first.poll - first.writMotion = 36 ∧ second.poll - second.writMotion = 31 := by decide

/-- Holding the 46-day gap fixed, adding a strictly intervening sitting
changes the agreement property. The schedules are synthetic controls. -/
theorem equal_gap_two_schedules :
    AgreeAfterPoll first [38, 84] ∧ ¬ AgreeAfterPoll first [38, 40, 84] := by
  constructor
  · apply (sitting_agreement _ _).mpr
    intro d listed after
    simp [first] at listed after ⊢
    omega
  · intro agree
    have invalid := (sitting_agreement first [38, 40, 84]).mp agree 40 (by simp) (by decide)
    exact (by decide : ¬ first.oath ≤ 40) invalid

end CommonsOathClock
