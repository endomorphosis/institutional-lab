import Std

/-! Conditional arithmetic for a filing-versioned, service-triggered clock.
Days are integer offsets from a chosen epoch. This is not a certification of
governing authority, valid service, court procedure, or calendar exceptions. -/
namespace OregonSmallClaimsClock

def duration (cutoff filed : Int) : Int :=
  if filed < cutoff then 14 else 30

def elapsed (served evaluated : Int) : Int := evaluated - served

/-- Only use the label with supplied valid service. Chronology here rules out
service before filing or evaluation before service. Endpoints are inclusive. -/
def withinDays (cutoff filed served evaluated : Int) : Prop :=
  filed ≤ served ∧ 0 ≤ elapsed served evaluated ∧
    elapsed served evaluated ≤ duration cutoff filed

theorem duration_by_filing (cutoff filed : Int) :
    (duration cutoff filed = 14 ↔ filed < cutoff) ∧
    (duration cutoff filed = 30 ↔ cutoff ≤ filed) := by
  unfold duration
  split <;> omega

theorem inclusive_service_endpoints (cutoff filed served evaluated : Int)
    (ordered : filed ≤ served) :
    withinDays cutoff filed served evaluated ↔
      served ≤ evaluated ∧ evaluated ≤ served + duration cutoff filed := by
  unfold withinDays elapsed
  omega

/-- For the same valid service and evaluation clocks, the post-cutoff
cohort is within its baseline while the earlier cohort is not exactly
for elapsed days greater than fourteen and at most thirty. -/
theorem filing_version_disagreement (cutoff oldFile newFile served evaluated : Int)
    (pre : oldFile < cutoff) (post : cutoff ≤ newFile)
    (fileBeforeService : newFile ≤ served) :
    ((¬ withinDays cutoff oldFile served evaluated) ∧
      withinDays cutoff newFile served evaluated) ↔
      14 < elapsed served evaluated ∧ elapsed served evaluated ≤ 30 := by
  have hold := (duration_by_filing cutoff oldFile).1.mpr pre
  have hnew := (duration_by_filing cutoff newFile).2.mpr post
  unfold withinDays
  rw [hold, hnew]
  omega

/-- A predicate with only service and evaluation as inputs cannot reproduce
both filing-version labels in the disagreement interval. -/
theorem service_evaluation_only_impossible (cutoff oldFile newFile served evaluated : Int)
    (pre : oldFile < cutoff) (post : cutoff ≤ newFile)
    (fileBeforeService : newFile ≤ served)
    (lower : 14 < elapsed served evaluated) (upper : elapsed served evaluated ≤ 30) :
    ¬ ∃ classify : Int → Int → Prop,
      (classify served evaluated ↔ withinDays cutoff oldFile served evaluated) ∧
      (classify served evaluated ↔ withinDays cutoff newFile served evaluated) := by
  obtain ⟨oldOver, newWithin⟩ :=
    (filing_version_disagreement cutoff oldFile newFile served evaluated
      pre post fileBeforeService).mpr ⟨lower, upper⟩
  rintro ⟨classify, oldLabel, newLabel⟩
  exact oldOver (oldLabel.mp (newLabel.mpr newWithin))

/-- Epoch 2026-01-01. Same Jan 6 service and Jan 26 evaluation, but
Dec 31 filing and Jan 1 filing select different durations and labels. -/
theorem cutoff_boundary_witness :
    duration 0 (-1) = 14 ∧ duration 0 0 = 30 ∧ elapsed 5 25 = 20 ∧
    ¬ withinDays 0 (-1) 5 25 ∧ withinDays 0 0 5 25 := by
  unfold withinDays elapsed duration
  decide

end OregonSmallClaimsClock
