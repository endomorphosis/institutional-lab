import IssuanceExposureWindow
open IssuanceExposureWindow

example : elapsed 71 30 70 = 40 ∧ elapsed 71 70 90 = 1 ∧
    elapsed 90 70 90 = 20 := by decide

-- Sharp contribution bounds for the observed 29–35 day bin to days 30–70.
example (delay : Int) (hl : 29 ≤ delay) (hh : delay ≤ 35) :
    0 ≤ 100 * elapsed delay 30 70 ∧ 100 * elapsed delay 30 70 ≤ 500 := by
  have h := closed_bin delay 29 35 30 70 100 hl hh (by decide)
  change 0 ≤ 100 * elapsed delay 30 70 ∧ 100 * elapsed delay 30 70 ≤ 500 at h
  exact h
