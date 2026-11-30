import Std

namespace SparseOfficeSnapshots

variable {α : Type} [DecidableEq α]

def endHere (a b : Option α) : Nat :=
  if a.isSome && a != b then 1 else 0

def endCount (a : Option α) : List (Option α) → Nat
  | [] => 0
  | b :: tail => endHere a b + endCount b tail

def finish (a : Option α) : List (Option α) → Option α
  | [] => a
  | b :: tail => finish b tail

theorem occupied_unchanged_if_zero (x : α) (tail : List (Option α))
    (h : endCount (some x) tail = 0) : finish (some x) tail = some x := by
  induction tail with
  | nil => rfl
  | cons b tail ih =>
    simp only [endCount] at h
    have hz : endHere (some x) b = 0 := by omega
    have same : b = some x := by
      by_cases he : some x = b
      · exact he.symm
      · simp [endHere, he] at hz
    subst b
    have ht : endCount (some x) tail = 0 := by omega
    exact ih ht

theorem snapshot_lower_bound (start : Option α) (tail : List (Option α)) :
    endHere start (finish start tail) ≤ endCount start tail := by
  cases start with
  | none => simp [endHere]
  | some x =>
    by_cases h : endCount (some x) tail = 0
    · simp [endHere, occupied_unchanged_if_zero x tail h, h]
    · unfold endHere
      split <;> omega

theorem gap_accounting (truthA truthB sparseA sparseB : Int) :
    (truthA - truthB) - (sparseA - sparseB) = (truthA - sparseA) - (truthB - sparseB) := by omega

def calendarCounts : List (Option α × List (Option α)) → Nat × Nat
  | [] => (0, 0)
  | (start, tail) :: rest =>
    let counts := calendarCounts rest
    (endHere start (finish start tail) + counts.1, endCount start tail + counts.2)

theorem matched_calendar_refinement (windows : List (Option α × List (Option α))) :
    (calendarCounts windows).1 ≤ (calendarCounts windows).2 := by
  induction windows with
  | nil => simp [calendarCounts]
  | cons window rest ih =>
    obtain ⟨start, tail⟩ := window
    exact Nat.add_le_add (snapshot_lower_bound start tail) ih

-- q is a positive scale; p is the added forecast count at that scale.
def scaledCalibrationGain (q p : Int) : List Int → Int
  | [] => 0
  | r :: rest => (q*r)*(q*r) - (q*r-p)*(q*r-p) + scaledCalibrationGain q p rest

theorem scaled_calibration_gain (q p : Int) (misses : List Int) :
    scaledCalibrationGain q p misses =
      p * (2*q*misses.sum - (↑misses.length : Int)*p) := by
  induction misses with
  | nil => simp [scaledCalibrationGain]
  | cons r rest ih =>
    rw [show (2 : Int) = 1 + 1 by decide] at ih ⊢
    simp only [scaledCalibrationGain, ih, List.sum_cons, List.length_cons,
      Int.natCast_succ, Int.mul_sub, Int.sub_mul, Int.mul_add,
      Int.add_mul, Int.one_mul, Int.mul_one]
    simp only [Int.mul_left_comm, Int.mul_comm, Int.mul_assoc]
    omega

theorem positive_calibration_gain_iff (q p : Int) (misses : List Int) (hp : 0 < p) :
    0 < scaledCalibrationGain q p misses ↔ (↑misses.length : Int) * p < 2*q*misses.sum := by
  rw [scaled_calibration_gain]
  constructor
  · intro h
    by_cases hn : (↑misses.length : Int) * p < 2*q*misses.sum
    · exact hn
    have nn : 2*q*misses.sum - (↑misses.length : Int)*p ≤ 0 := by omega
    have := Int.mul_nonpos_of_nonneg_of_nonpos (Int.le_of_lt hp) nn
    omega
  · intro h
    exact Int.mul_pos hp (Int.sub_pos_of_lt h)

end SparseOfficeSnapshots
