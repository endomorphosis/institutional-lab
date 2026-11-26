import CmtoPhaseTwo

open CmtoPhaseTwo

example : 169 + 239 = 408 :=
  (full_frontier_witness 239 (by decide) (by decide)).2.2.2.2
example : 66 + 342 = 408 :=
  (full_frontier_witness 342 (by decide) (by decide)).2.2.2.2
example : ¬ (408 ≤ 66 + 239) := by decide
