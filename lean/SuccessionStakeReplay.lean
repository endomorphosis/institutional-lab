import Std

namespace SuccessionStakeReplay

/-- Integer-scaled cost: a retained share pays the full horizon; the
remaining share pays only to the end of the initial exposure horizon. -/
def cost (retained remainder limited full : Int) : Int :=
  retained * full + remainder * limited

theorem cost_mono_horizon (retained remainder short long full : Int)
    (hr : 0 ≤ remainder) (ht : short ≤ long) :
    cost retained remainder short full ≤ cost retained remainder long full := by
  have h := Int.mul_le_mul_of_nonneg_left ht hr
  simp only [cost]
  omega

theorem cost_le_full (retained remainder limited full : Int)
    (hr : 0 ≤ remainder) (ht : limited ≤ full) :
    cost retained remainder limited full ≤ (retained+remainder)*full := by
  have h := cost_mono_horizon retained remainder limited full full hr ht
  simpa [cost, Int.add_mul] using h

theorem cost_ge_unretained (retained remainder limited full : Int)
    (hr : 0 ≤ retained) (ht : limited ≤ full) :
    (retained+remainder)*limited ≤ cost retained remainder limited full := by
  have h := Int.mul_le_mul_of_nonneg_left ht hr
  simp only [cost, Int.add_mul]
  omega

/-- A separated endpoint of a valid loss interval identifies a strict choice. -/
theorem strict_choice_on_bounds (actual lower upper gain : Int)
    (h : lower ≤ actual ∧ actual ≤ upper) :
    (upper < gain → actual < gain) ∧ (gain < lower → gain < actual) :=
  ⟨fun p => Int.lt_of_le_of_lt h.2 p, fun p => Int.lt_of_lt_of_le p h.1⟩

end SuccessionStakeReplay
