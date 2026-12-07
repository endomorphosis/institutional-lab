import NycAhsDeadline
open NycAhsDeadline

example : (216 : Int)*122 - 244*107 = 244 := lower_attained
example : (122 : Int)*296 < 187*324 := missing_half_split_reverses.1
example : (107 : Int)*324 < 202*296 := missing_half_split_reverses.2
example : (761 : Int) < 789 := by decide
