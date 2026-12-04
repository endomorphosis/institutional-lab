import Std

namespace QueueRouteBalance

def arrivalChange (ab ac ba bc ca cb : Int) : Int × Int × Int :=
  (ba + ca, ab + cb, ac + bc)

def departureChange (ab ac ba bc ca cb : Int) : Int × Int × Int :=
  (ab + ac, ba + bc, ca + cb)

def occupancyChange (ab ac ba bc ca cb : Int) : Int × Int × Int :=
  let (a, b, c) := arrivalChange ab ac ba bc ca cb
  let (x, y, z) := departureChange ab ac ba bc ca cb
  (a - x, b - y, c - z)

theorem occupancy_conserves (ab ac ba bc ca cb : Int) :
    let (a, b, c) := occupancyChange ab ac ba bc ca cb
    a + b + c = 0 := by
  simp only [occupancyChange, arrivalChange, departureChange]
  omega

-- A founder who switches destination contributes no change to crossing
-- count and two units of route change before across-person cancellations.
theorem switch_routes :
    (-1 : Int) + 1 = 0 ∧ ((-1 : Int).natAbs + (1 : Int).natAbs = 2) := by decide

theorem pooling_can_only_cancel (changes : List Int) :
    changes.sum.natAbs ≤ (changes.map Int.natAbs).sum := by
  induction changes with
  | nil => decide
  | cons x xs ih =>
    simp only [List.sum_cons, List.map_cons]
    exact Nat.le_trans (Int.natAbs_add_le x xs.sum) (Nat.add_le_add_left ih x.natAbs)

end QueueRouteBalance
