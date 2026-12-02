import Std

namespace FounderJointTransition

/-- Count the records for which a Boolean predicate is true. -/
def hits {α : Type} (event : α → Bool) : List α → Nat
  | [] => 0
  | x :: xs => (if event x then 1 else 0) + hits event xs

/-- If each event is covered by a row or column predicate, the total event
    count cannot exceed the combined row and column capacities. -/
theorem cover_bound {α : Type} (event row col : α → Bool) (xs : List α)
    (h : ∀ x, event x = true → row x = true ∨ col x = true) :
    hits event xs ≤ hits row xs + hits col xs := by
  induction xs with
  | nil => simp [hits]
  | cons x tail ih =>
    have hx := h x
    cases he : event x <;> cases hr : row x <;> cases hc : col x <;>
      simp [hits, he, hr, hc] at * <;> omega

/-- Complementary counts partition the same founder roster. -/
theorem complement_count {α : Type} (event : α → Bool) (xs : List α) :
    hits event xs + hits (fun x => !(event x)) xs = xs.length := by
  induction xs with
  | nil => rfl
  | cons x tail ih =>
    cases he : event x <;> simp [hits, he] <;> omega

/-- A cover of the complement supplies the dual lower bound. -/
theorem lower_of_complement_cover {α : Type} (event row col : α → Bool) (xs : List α)
    (h : ∀ x, (!(event x)) = true → row x = true ∨ col x = true) :
    xs.length - (hits row xs + hits col xs) ≤ hits event xs := by
  have hu := cover_bound (fun x => !(event x)) row col xs h
  have ht := complement_count event xs
  omega

/-- When a partial matching already attains the upper certificate, no
    residual completion with the certified full capacity can add hits. -/
theorem saturated_completion {α : Type} (event row col : α → Bool)
    (prefixPairs residual : List α) (cap : Nat)
    (h : ∀ x, event x = true → row x = true ∨ col x = true)
    (hs : hits event prefixPairs = cap)
    (hc : hits row (prefixPairs ++ residual) + hits col (prefixPairs ++ residual) = cap) :
    hits event (prefixPairs ++ residual) = cap := by
  have append_hits : ∀ xs ys : List α, hits event (xs ++ ys) = hits event xs + hits event ys := by
    intro xs ys
    induction xs with
    | nil => simp [hits]
    | cons x tail ih => simp [hits, ih, Nat.add_assoc]
  have hb := cover_bound event row col (prefixPairs ++ residual) h
  rw [hc, append_hits, hs] at hb
  rw [append_hits, hs]
  omega

end FounderJointTransition
