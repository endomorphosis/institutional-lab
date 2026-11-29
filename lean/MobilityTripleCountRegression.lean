import MobilityTripleCount

open MobilityTripleCount

example : unorderedTriples (List.replicate 11 true) = 165 := by decide
example : unorderedTriples [false, true, false, true, true] = 1 := by decide
example : unorderedTriples [true, true, false] = 0 := by decide
