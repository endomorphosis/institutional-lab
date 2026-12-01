import Std

namespace DiversionTailBounds

/-- A row contains a nonnegative drop in the discount weight and a signed cash
amount. The weight at a row is the sum of the drops from that row onward. -/
abbrev Row := Nat × Int

def gapMass : List Row → Int
  | [] => 0
  | (g, _) :: rest => (g : Int) + gapMass rest

def weighted : List Row → Int
  | [] => 0
  | (g, x) :: rest => x * ((g : Int) + gapMass rest) + weighted rest

def prefixScore (start : Int) : List Row → Int
  | [] => 0
  | (g, x) :: rest => (start + x) * (g : Int) + prefixScore (start + x) rest

theorem prefix_shift (rows : List Row) (a b : Int) :
    prefixScore (a + b) rows = a * gapMass rows + prefixScore b rows := by
  induction rows generalizing a b with
  | nil => simp [prefixScore, gapMass]
  | cons row tail ih =>
    obtain ⟨g, x⟩ := row
    simp only [prefixScore, gapMass]
    rw [show a + b + x = a + (b + x) by omega, ih a (b + x)]
    simp only [Int.add_mul, Int.mul_add]
    omega

/-- Discrete summation by parts: cash weighted by descending nonnegative
weights equals cumulative cash weighted by the corresponding nonnegative drops. -/
theorem weighted_eq_prefix (rows : List Row) : weighted rows = prefixScore 0 rows := by
  induction rows with
  | nil => rfl
  | cons row tail ih =>
    obtain ⟨g, x⟩ := row
    simp only [weighted, prefixScore, Int.zero_add, ih]
    have h := prefix_shift tail x 0
    simp only [Int.add_zero] at h
    rw [h, Int.mul_add]
    omega

/-- Carry the two signed cumulative cash totals on the same weight-drop schedule. -/
def prefixDominates (a b : Int) : List (Nat × Int × Int) → Prop
  | [] => True
  | (_, x, y) :: tail => a + x ≤ b + y ∧ prefixDominates (a + x) (b + y) tail

theorem prefixScore_mono (rows : List (Nat × Int × Int)) (a b : Int)
    (h : prefixDominates a b rows) :
    prefixScore a (rows.map fun (g, x, _) => (g, x)) ≤
      prefixScore b (rows.map fun (g, _, y) => (g, y)) := by
  induction rows generalizing a b with
  | nil => simp [prefixScore]
  | cons row tail ih =>
    obtain ⟨g, x, y⟩ := row
    simp only [prefixDominates] at h
    simp only [List.map_cons, prefixScore]
    exact Int.add_le_add (Int.mul_le_mul_of_nonneg_right h.1 (Int.ofNat_nonneg g))
      (ih (a + x) (b + y) h.2)

/-- Any tail whose cumulative cash is bounded above by a witness at each
prefix has no greater discounted value, with integer-scaled weights. -/
theorem weighted_mono (rows : List (Nat × Int × Int))
    (h : prefixDominates 0 0 rows) :
    weighted (rows.map fun (g, x, _) => (g, x)) ≤
      weighted (rows.map fun (g, _, y) => (g, y)) := by
  simp only [weighted_eq_prefix]
  exact prefixScore_mono rows 0 0 h

theorem capped_prefix (signedPrefix absolutePrefix budget capacity : Int)
    (hAbs : signedPrefix ≤ absolutePrefix)
    (hBudget : absolutePrefix ≤ budget)
    (hCap : absolutePrefix ≤ capacity) :
    signedPrefix ≤ min budget capacity := by omega

end DiversionTailBounds
