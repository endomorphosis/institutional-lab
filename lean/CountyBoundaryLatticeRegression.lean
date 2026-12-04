import CountyBoundaryLattice
open CountyBoundaryLattice

example : net (unionBoundary ⟨25, 20⟩ ⟨22, 30⟩ 4 7) = -3 := by decide
example : net (unionBoundary ⟨25, 20⟩ ⟨22, 30⟩ (-4) 7) = -3 := by decide
example : 0 < net (extendBoundary ⟨10, 12⟩ 5 2) :=
  (negative_to_positive ⟨10, 12⟩ 5 2).mpr (by decide)
example : net (extendBoundary ⟨10, 12⟩ 4 2) = 0 := by decide
