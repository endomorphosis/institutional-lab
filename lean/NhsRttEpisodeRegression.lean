import NhsRttEpisode
open NhsRttEpisode

example : within18 (reportedAge 140 (some 135)) = true := by decide
example : within18 (reportedAge 140 (some 0)) = false := by decide
example : reportedAge 135 (some 135) = some 0 := by decide
example : 1 * 2 < (1 + 1) * 2 := one_reset_strictly_raises_share 1 2 (by decide)
