import CalendarAdjacency
import CalendarRunBounds

/-! Observation bounds for multi-adult household reports under a stipulated
distinct-day union. The questionnaire and the respondents are not modeled. -/
namespace AdultRosterCalendar

open CalendarAdjacency
open CalendarRunBounds

/-- Give the first n affected days to two alternating adults and pad with
unaffected days. The two adults start with opposite values. -/
def alternating (n pad : Nat) (first : Bool) : List Bool :=
  match n with
  | 0 => List.replicate pad false
  | n + 1 => first :: alternating n pad (!first)

theorem alternating_union (n pad : Nat) (first : Bool) :
    List.zipWith (fun a b => a || b)
      (alternating n pad first) (alternating n pad (!first)) =
        List.replicate n true ++ List.replicate pad false := by
  induction n generalizing first with
  | zero =>
    have step (k : Nat) : List.zipWith (fun a b => a || b)
        (List.replicate k false) (List.replicate k false) = List.replicate k false := by
      induction k with
      | zero => rfl
      | succ k ih => simp [List.replicate_succ, ih]
    simp [alternating, step]
  | succ n ih =>
    cases first
    · simpa [alternating, List.replicate_succ] using congrArg (List.cons true) (ih true)
    · simpa [alternating, List.replicate_succ] using congrArg (List.cons true) (ih false)

private theorem false_head (xs : List Bool) : pair (false :: xs) = pair xs := by
  cases xs <;> simp [pair]

private theorem true_false_head (xs : List Bool) :
    pair (true :: false :: xs) = pair xs := by
  simp [pair, false_head]

private theorem false_pad (k : Nat) : pair (List.replicate k false) = false := by
  induction k with
  | zero => rfl
  | succ k ih => simpa [List.replicate_succ, false_head] using ih

/-- Even an uninterrupted sequence of positive household days can have no
individual adjacent pair. -/
theorem alternating_no_pair (n pad : Nat) (first : Bool) :
    pair (alternating n pad first) = false := by
  match n with
  | 0 => simpa [alternating] using false_pad pad
  | 1 =>
    cases first
    · simp [alternating, false_head, false_pad]
    · cases pad <;> simp [alternating, List.replicate_succ, pair, false_head, false_pad]
  | n + 2 =>
    cases first
    · simpa [alternating, false_head] using alternating_no_pair (n + 1) pad true
    · simpa [alternating, true_false_head] using alternating_no_pair n pad true

/-- If everyone has at most k positive days, their union can cover at
most number of adults times k days, even with overlap. The bound using
the sum of adult counts is the union-count premise. -/
theorem union_capacity (counts : List Nat) (days cap : Nat)
    (bound : days ≤ totalDays counts) (h : capped cap counts) :
    days ≤ counts.length * cap :=
  Nat.le_trans bound (run_capacity counts cap h)

end AdultRosterCalendar
