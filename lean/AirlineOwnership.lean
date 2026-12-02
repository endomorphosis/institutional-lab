import Std

namespace AirlineOwnership

-- These are numerator and mass identities. Division by the common squared
-- positive mass and multiplication by 10,000 are measurement conventions.
theorem same_mass (a b c other : Int) :
    (a + b) + (c + other) = (a + b + c) + other := (Int.add_assoc (a + b) c other).symm

theorem two_delta (a b otherSquares : Int) :
    (a + b) * (a + b) + otherSquares =
      (a * a + b * b + otherSquares) + 2 * (a * b) := by
  simp only [Int.add_mul, Int.mul_add]
  rw [Int.mul_comm b a]
  omega

theorem three_delta (a b c otherSquares : Int) :
    (a + b + c) * (a + b + c) + otherSquares =
      (a * a + b * b + c * c + otherSquares) +
      2 * (a * b) + 2 * ((a + b) * c) := by
  calc
    _ = ((a + b) * (a + b) + c * c + otherSquares) + 2 * ((a + b) * c) :=
      two_delta (a + b) c otherSquares
    _ = _ := by
      have h := two_delta a b 0
      omega

theorem positive_increment (a b : Int) (ha : 0 < a) (hb : 0 < b) :
    0 < 2 * (a * b) := by
  have h := Int.mul_pos ha hb
  omega

end AirlineOwnership
