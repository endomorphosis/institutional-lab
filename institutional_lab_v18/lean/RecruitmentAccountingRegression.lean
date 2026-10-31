import RecruitmentAccounting
open RecruitmentAccounting
-- Exact legacy and alternative local fixtures (not population predictions).
example : unfedMatures 2 3 24 ∧ ¬ unfedMatures 4 3 24 := by decide
example : ¬ unfedMatures 3 3 24 := by decide
example : coversMeals 4 2 ∧ ¬ coversMeals 4 4 := by decide
example : coversMeals (4+4) 4 := by decide
example : bondFeasible 0 0 1 1 ∧ ¬ bondFeasible 2 0 1 1 := by decide
example : ¬ birthAffordable 2 0 0 1 1 := by decide
example : ¬ birthAffordable 2 2 2 3 3 := by decide
example : birthAffordable 2 2 2 4 4 := by decide
example : matured [.recruited, .postMaturityDeath, .adultCensored,
    .preMaturityDeath, .juvenileCensored] = 3 := by decide
example : count .recruited [.recruited, .postMaturityDeath, .adultCensored,
    .preMaturityDeath, .juvenileCensored] = 1 := by decide
example : parentCredits 7 = 14 := by decide
