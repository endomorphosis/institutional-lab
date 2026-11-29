import MobilityPairCount

open MobilityPairCount

example : unorderedPairs (List.replicate 11 true) = 55 := by decide
example : unorderedPairs [false, true, false, true, true, false] = 3 := by decide
example : unorderedPairs [false, true, false] = 0 := by decide
