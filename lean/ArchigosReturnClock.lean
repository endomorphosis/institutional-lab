import Std

namespace ArchigosReturnClock

/-- Integer day indices. The archive distinguishes terminal spells from cutoffs. -/
structure Spell where
  state : Nat
  person : Nat
  startDay : Int
  endDay : Int
  terminal : Bool

/-- Same archive state and person, earlier start, completed by the index start. -/
def eligible (index prior : Spell) : Bool :=
  decide (prior.state = index.state) && decide (prior.person = index.person) &&
  decide (prior.startDay < index.startDay) && decide (prior.endDay ≤ index.startDay) &&
  prior.terminal

def priorCount (index : Spell) (rows : List Spell) : Nat :=
  (rows.filter (eligible index)).length

theorem current_or_future_ineligible (index prior : Spell)
    (h : index.startDay ≤ prior.startDay) : eligible index prior = false := by
  have hs : ¬ prior.startDay < index.startDay := by omega
  simp [eligible, hs]

theorem append_current_or_future (index : Spell) (past future : List Spell)
    (h : ∀ r ∈ future, index.startDay ≤ r.startDay) :
    priorCount index (past ++ future) = priorCount index past := by
  have hnone : future.filter (eligible index) = [] := by
    induction future with
    | nil => rfl
    | cons r rs ih =>
      have hr := current_or_future_ineligible index r (h r (by simp))
      rw [List.filter_cons, hr]
      exact ih (fun s hs => h s (by simp [hs]))
  simp [priorCount, List.filter_append, hnone]

theorem terminal_on_boundary_included (index prior : Spell)
    (hs : prior.state = index.state) (hp : prior.person = index.person)
    (hb : prior.startDay < index.startDay) (he : prior.endDay = index.startDay)
    (ht : prior.terminal = true) : eligible index prior = true := by
  simp [eligible, hs, hp, hb, he, ht]

/-- Moving the observation date forward preserves eligibility for the same
state/person pair. This does not imply any persistence of fitted hazards. -/
theorem retain_at_later_clock (index later prior : Spell)
    (hs : index.state = later.state) (hp : index.person = later.person)
    (ht : index.startDay ≤ later.startDay) (h : eligible index prior = true) :
    eligible later prior = true := by
  simp [eligible, Bool.and_eq_true] at h ⊢
  rcases h with ⟨⟨⟨⟨s, p⟩, a⟩, b⟩, e⟩
  exact ⟨⟨⟨⟨s.trans hs, p.trans hp⟩, by omega⟩, by omega⟩, e⟩

end ArchigosReturnClock
