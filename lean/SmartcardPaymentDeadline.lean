import Std.Tactic

namespace SmartcardPaymentDeadline

def timely (lag : Int) : Int := if lag ≤ 14 then 1 else 0
def distance (z : Int) : Int := if 0 ≤ z then z else -z

def timelyMass : List Int → Int
  | [] => 0
  | x :: xs => timely x + timelyMass xs

def deviationMass : List Int → Int
  | [] => 0
  | x :: xs => distance (x - 34) + deviationMass xs

def signedMass : List Int → Int
  | [] => 0
  | x :: xs => (x - 34) + signedMass xs

theorem deadline_costs_lower_deviation (x : Int) :
    40 * timely x ≤ distance (x - 34) - (x - 34) := by
  by_cases h : x ≤ 14 <;> by_cases k : 0 ≤ x - 34 <;>
    simp [timely, distance, h, k] <;> omega

theorem aggregate_deadline_bound (xs : List Int) :
    40 * timelyMass xs ≤ deviationMass xs - signedMass xs := by
  induction xs with
  | nil => simp [timelyMass, deviationMass, signedMass]
  | cons x xs ih =>
    simp only [timelyMass, deviationMass, signedMass]
    have localBound := deadline_costs_lower_deviation x
    omega

theorem fixed_reference_ceiling (xs : List Int)
    (centered : signedMass xs = 0)
    (deviation : deviationMass xs = 12 * (xs.length : Int)) :
    10 * timelyMass xs ≤ 3 * (xs.length : Int) := by
  have bound := aggregate_deadline_bound xs
  omega

theorem variable_reference_row_count (n : Int) :
    8 * (n - 1) + 3 + 2 + 3 = 8 * n := by omega

theorem variable_reference_lag_sum (n : Int) :
    8 * (n - 1) * 14 + 3 * (14 + 4*n) + 2 * (14 + 20*n) + 3 * (14 + 36*n) =
      34 * (8*n) := by omega

theorem variable_reference_deviation_sum (n : Int) (h : 0 < n) :
    3 * distance ((14 + 4*n) - (14 + 20*n)) +
    2 * distance ((14 + 20*n) - (14 + 20*n)) +
    3 * distance ((14 + 36*n) - (14 + 20*n)) = 12 * (8*n) := by
  have low : ¬ 0 ≤ (14 + 4*n) - (14 + 20*n) := by omega
  have high : 0 ≤ (14 + 36*n) - (14 + 20*n) := by omega
  simp [distance, low, high]
  omega

theorem variable_reference_timely_sum (n : Int) (h : 0 < n) :
    8 * (n - 1) * timely 14 + 3 * timely (14 + 4*n) +
    2 * timely (14 + 20*n) + 3 * timely (14 + 36*n) = 8 * (n - 1) := by
  have a : ¬ 14 + 4*n ≤ 14 := by omega
  have b : ¬ 14 + 20*n ≤ 14 := by omega
  have c : ¬ 14 + 36*n ≤ 14 := by omega
  simp [timely, a, b, c]

end SmartcardPaymentDeadline
