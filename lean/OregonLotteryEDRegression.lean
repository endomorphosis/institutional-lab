import OregonLotteryED

open OregonLotteryED

example : people (fun a => a.1 && a.2) [(true,true),(false,true),(true,false)] = 1 := by decide
example : capResidual 0 44 = 4 := by decide
example : capResidual 44 44 = -14 := by decide
example : capResidual 0 0 = 0 := by decide
