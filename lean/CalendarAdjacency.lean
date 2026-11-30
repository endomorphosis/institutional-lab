import Std

namespace CalendarAdjacency

def count : List Bool → Nat
  | [] => 0
  | b :: tail => (if b then 1 else 0) + count tail

def pair : List Bool → Bool
  | a :: b :: tail => (a && b) || pair (b :: tail)
  | _ => false

theorem no_pair_count (xs : List Bool) (h : pair xs = false) :
    2 * count xs ≤ xs.length + 1 := by
  match xs with
  | [] => decide
  | [a] => cases a <;> decide
  | false :: b :: tail =>
    have htail : pair (b :: tail) = false := by simpa [pair] using h
    have ih := no_pair_count (b :: tail) htail
    simp only [count, Bool.false_eq_true, if_false, Nat.zero_add, List.length_cons]
    simp only [List.length_cons, count] at ih
    omega
  | true :: false :: tail =>
    have htail : pair tail = false := by
      cases tail with
      | nil => rfl
      | cons a tail => simpa [pair] using h
    have ih := no_pair_count tail htail
    simp only [count, if_true, Bool.false_eq_true, if_false, Nat.zero_add, List.length_cons]
    omega
  | true :: true :: tail => simp [pair] at h

theorem sixteenth_day_forces_pair (xs : List Bool) (len : xs.length = 30)
    (days : 16 ≤ count xs) : pair xs = true := by
  cases h : pair xs with
  | true => rfl
  | false =>
    have k := no_pair_count xs h
    omega

theorem pair_needs_two (xs : List Bool) (h : pair xs = true) : 2 ≤ count xs := by
  match xs with
  | [] => simp [pair] at h
  | [a] => cases a <;> simp [pair] at h
  | false :: b :: tail =>
    have ih := pair_needs_two (b :: tail) (by simpa [pair] using h)
    simpa [count] using ih
  | true :: false :: tail =>
    have hp : pair (false :: tail) = true := by simpa [pair] using h
    have ih := pair_needs_two (false :: tail) hp
    simp [count] at ih
    simp only [count, if_true]
    omega
  | true :: true :: tail =>
    simp only [count, if_true]
    omega

end CalendarAdjacency
