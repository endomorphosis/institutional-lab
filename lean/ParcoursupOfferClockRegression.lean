import ParcoursupOfferClock
open ParcoursupOfferClock

-- Two formation rows force a cross-label overlap hidden by pooling.
example : max (0 : Int) (2+2-2) + max 0 (0+0-2) = 2 := by decide
example : max (0 : Int) (2+0+2+0-(2+2)) = 0 := by decide
example : (69175 : Int)-56658 = 70691-58174 := by decide
example : (37692 : Int)-25175 = 70691-58174 := by decide
