import Std

namespace ParcelHeadroomBounds

def captured (lift : Nat) (slack : List Nat) : Nat :=
  (slack.map (fun s => min s lift)).sum

theorem lower_bound (lift : Nat) (slack : List Nat) :
    min slack.sum lift ≤ captured lift slack := by
  induction slack with
  | nil => simp [captured]
  | cons s rest ih =>
    simp only [List.sum_cons, captured, List.map_cons] at *
    omega

theorem upper_bound (lift : Nat) (slack : List Nat) :
    captured lift slack ≤ min slack.sum (slack.length * lift) := by
  induction slack with
  | nil => simp [captured]
  | cons s rest ih =>
    simp only [List.sum_cons, captured, List.map_cons, List.length_cons, Nat.add_mul,
      Nat.one_mul] at *
    omega

-- 'more' counts parcels in addition to the last parcel. Put any slack
-- beyond all per-parcel limits on that last parcel.
def packed (more total lift : Nat) : List Nat :=
  match more with
  | 0 => [total]
  | n+1 => min total lift :: packed n (total - min total lift) lift

theorem packed_length (more total lift : Nat) :
    (packed more total lift).length = more+1 := by
  induction more generalizing total with
  | zero => rfl
  | succ n ih => simp [packed, ih]

theorem packed_sum (more total lift : Nat) :
    (packed more total lift).sum = total := by
  induction more generalizing total with
  | zero => simp [packed]
  | succ n ih =>
    simp only [packed, List.sum_cons, ih]
    omega

theorem upper_attained (more total lift : Nat) :
    captured lift (packed more total lift) = min total ((more+1)*lift) := by
  induction more generalizing total with
  | zero => simp [packed, captured]
  | succ n ih =>
    have h := ih (total - min total lift)
    change min (min total lift) lift + captured lift (packed n (total - min total lift) lift) =
      min total ((n+1+1)*lift)
    rw [h]
    simp only [Nat.add_mul, Nat.one_mul]
    omega

theorem concentrated_attains_lower (more total lift : Nat) :
    captured lift (total :: List.replicate more 0) = min total lift := by
  induction more with
  | zero => simp [captured]
  | succ n ih =>
    simp only [captured, List.replicate_succ, List.map_cons, List.sum_cons, Nat.zero_min,
      Nat.zero_add] at *
    exact ih

end ParcelHeadroomBounds
