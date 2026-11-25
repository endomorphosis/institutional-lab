import Std.Tactic

namespace ActionDependentWait

/-- Timely probabilities and cutoff are expressed at the same integer scale. -/
theorem upper_bound (lawful split loL hiS cutoff : Int)
    (hl : loL ≤ lawful) (hs : split ≤ hiS) (hc : 95*hiS - 60*loL ≤ cutoff) :
    95*split - 60*lawful ≤ cutoff := by omega

theorem open_lower_bound (lawful split hiL loS cutoff : Int)
    (hl : lawful ≤ hiL) (hs : loS < split) (hc : cutoff ≤ 95*loS - 60*hiL) :
    cutoff < 95*split - 60*lawful := by omega

theorem diagonal (t cutoff : Int) :
    (cutoff < 95*t - 60*t) ↔ cutoff < 35*t := by omega

/-- Four-year upper CDF and a near-lower CDF, on a common scale of 24008000. -/
theorem four_year_swap :
    let high : Int := 19788594
    let low : Int := 6289220
    let scale : Int := 24008000
    35*high ≤ 31*scale ∧
    31*scale < 95*high - 60*low ∧
    95*low - 60*high ≤ 31*scale := by decide

/-- Check mass and the two shared moments in milliyears, using integer
    weights for each of the two support triples. -/
theorem four_year_matching_moments :
    (3143 : Int) + 6748 + 2109 = 12000 ∧
    (6748 : Int)*3000 + 2109*4000 = 12000*2390 ∧
    (6748 : Int)*3000^2 + 2109*4000^2 = 12000*7873000 ∧
    (314146539 : Int) + 674800000 + 210253061 = 1199199600 ∧
    (674800000 : Int)*3001 + 210253061*4000 = 1199199600*2390 ∧
    (674800000 : Int)*3001^2 + 210253061*4000^2 = 1199199600*7873000 ∧
    ((3143 : Int) + 6748)*4000 = 3297*12000 ∧
    (314146539 : Int)*1200400 = 314461*1199199600 := by decide

end ActionDependentWait
