import Std

namespace ClaimEventClocks

/-- A date is an integer ordinal, not a discount rate or a valuation. -/
def lag (event origin : Int) : Int := event - origin

theorem clock_shift (event oldClock newClock : Int) :
    lag event oldClock = lag event newClock + (newClock - oldClock) := by
  unfold lag
  omega

theorem before_all_iff (lo hi origin : Int) (h : lo ≤ hi) :
    (∀ day, lo ≤ day → day ≤ hi → lag day origin < 0) ↔ hi < origin := by
  unfold lag
  constructor
  · intro hf
    have hh := hf hi h (Int.le_refl hi)
    omega
  · intro hh day _ hd
    omega

theorem after_all_iff (lo hi origin : Int) (h : lo ≤ hi) :
    (∀ day, lo ≤ day → day ≤ hi → 0 < lag day origin) ↔ origin < lo := by
  unfold lag
  constructor
  · intro hf
    have hl := hf lo (Int.le_refl lo) h
    omega
  · intro hl day hd _
    omega

/-- A single-day employment-aligned forfeiture can be strictly later
    than departure from office when the two origins differ. -/
theorem same_employment_day_after_office (office employment : Int)
    (h : office < employment) : lag employment employment = 0 ∧
      0 < lag employment office := by
  unfold lag
  omega

end ClaimEventClocks
