import Std

namespace IssuanceExposureWindow

def elapsed (delay start stop : Int) : Int :=
  max 0 (min delay stop - start)

theorem elapsed_mono (a b start stop : Int) (h : a ≤ b) :
    elapsed a start stop ≤ elapsed b start stop := by
  unfold elapsed
  omega

/-- Compare two starting days on the same clock, not independent draws from bins. -/
theorem partition (delay start cut stop : Int) (h₁ : start ≤ cut) (h₂ : cut ≤ stop) :
    elapsed delay start stop = elapsed delay start cut + elapsed delay cut stop := by
  unfold elapsed
  omega

theorem saturated (delay start stop : Int) (hs : start ≤ stop) (hd : stop ≤ delay) :
    elapsed delay start stop = stop - start := by
  unfold elapsed
  omega

theorem closed_bin (delay lo hi start stop mass : Int)
    (hl : lo ≤ delay) (hh : delay ≤ hi) (hn : 0 ≤ mass) :
    mass * elapsed lo start stop ≤ mass * elapsed delay start stop ∧
      mass * elapsed delay start stop ≤ mass * elapsed hi start stop :=
  ⟨Int.mul_le_mul_of_nonneg_left (elapsed_mono lo delay start stop hl) hn,
   Int.mul_le_mul_of_nonneg_left (elapsed_mono delay hi start stop hh) hn⟩

/-- When the late bin starts after the window ends, every event in it
contributes the whole window. No imputed upper duration is needed. -/
theorem late_bin_exact (delay lo start stop : Int) (hl : lo ≤ delay)
    (hs : start ≤ stop) (he : stop ≤ lo) :
    elapsed delay start stop = stop - start :=
  saturated delay start stop hs (by omega)

end IssuanceExposureWindow
