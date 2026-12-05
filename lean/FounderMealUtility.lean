import Lean

namespace FounderMealUtility

def headSlope : List Int → Int
  | [] => 0
  | x :: _ => x

def mass : List Int → Int
  | [] => 0
  | x :: xs => x + mass xs

def drops : List Int → List Int
  | [] => []
  | d :: ds => (d - headSlope ds) :: drops ds

def Diminishing : List Int → Prop
  | [] => True
  | d :: ds => headSlope ds ≤ d ∧ Diminishing ds

def slopePrefix : List Int → Nat → Int
  | [], _ => 0
  | _ :: _, 0 => 0
  | d :: ds, k + 1 => d + slopePrefix ds k

-- Positional coefficients multiply the caps 1, 2, ..., including saturated caps.
def capSum : List Int → Nat → Int
  | [], _ => 0
  | _ :: _, 0 => 0
  | w :: ws, k + 1 => w + mass ws + capSum ws k

theorem mass_drops (ds : List Int) : mass (drops ds) = headSlope ds := by
  induction ds with
  | nil => rfl
  | cons d ds ih => simp [drops, mass, headSlope, ih]

theorem drops_nonnegative (ds : List Int) (h : Diminishing ds) :
    ∀ w ∈ drops ds, 0 ≤ w := by
  induction ds with
  | nil => simp [drops]
  | cons d ds ih =>
    change headSlope ds ≤ d ∧ Diminishing ds at h
    intro w hw
    simp only [drops, List.mem_cons] at hw
    rcases hw with eq | tail
    · omega
    · exact ih h.2 w tail

theorem capped_representation (ds : List Int) (k : Nat) :
    capSum (drops ds) k = slopePrefix ds k := by
  induction ds generalizing k with
  | nil => rfl
  | cons d ds ih =>
    cases k with
    | zero => rfl
    | succ k => simp [drops, capSum, slopePrefix, mass_drops, ih]

def weighted : List (Int × Int) → Int
  | [] => 0
  | (w, v) :: xs => w * v + weighted xs

-- Applies to normalized rational mixtures after clearing positive denominators.
theorem weighted_band (xs : List (Int × Int)) (lo hi : Int)
    (valid : ∀ p ∈ xs, 0 ≤ p.1 ∧ lo ≤ p.2 ∧ p.2 ≤ hi) :
    lo * mass (xs.map Prod.fst) ≤ weighted xs ∧
      weighted xs ≤ hi * mass (xs.map Prod.fst) := by
  induction xs with
  | nil => simp [mass, weighted]
  | cons p xs ih =>
    rcases p with ⟨w, v⟩
    obtain ⟨hw, hl, hh⟩ := valid (w, v) (by simp)
    have tail := ih (fun p hp => valid p (List.mem_cons_of_mem _ hp))
    have lb : w * lo ≤ w * v := Int.mul_le_mul_of_nonneg_left hl hw
    have ub : w * v ≤ w * hi := Int.mul_le_mul_of_nonneg_left hh hw
    simp only [List.map_cons, Prod.fst, mass, weighted, Int.mul_add]
    rw [Int.mul_comm lo w, Int.mul_comm hi w]
    omega

end FounderMealUtility
