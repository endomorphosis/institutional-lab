import CmtoResidenceCoverage
open CmtoResidenceCoverage

-- Hypothetical 80% matched coverage; one unit is 1/1000000 of a cohort.
example : difference 250400 0 200000 = 50400 := by decide
example : difference 250400 200000 0 = 450400 := by decide
example : difference 250400 0 200000 - difference 297600 200000 0 = -447200 := by decide
example : difference 250400 200000 0 - difference 297600 0 200000 = 352800 := by decide
