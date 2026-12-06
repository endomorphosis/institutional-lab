import VoucherPortabilityClock

open VoucherPortabilityClock

-- Guidebook calendar-to-elapsed-day mapping from May 1.
example : resumedExpiry 59 14 23 = 68 := by decide
example : resumedExpiry 90 85 105 = 110 := by decide
example : ¬ noTimelyFiling 90 95 89 false := by
  intro h
  have := (no_timely_filing_requires_coverage 90 95 89 false h).1
  omega
example : ¬ visibleEffectiveContract 110 112 114 113 := by
  intro h
  have := h.2.2
  omega
