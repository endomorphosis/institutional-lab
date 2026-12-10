import OregonLotteryCoverage

open OregonLotteryCoverage

example : indicator true = indicator false + indicator (priorOnly true false) :=
  nested_endpoint_split true false (by simp)

example : ¬ ratioOverlap 24 223 123 := by
  simp only [ratioOverlap]
  decide

example : ratioOverlap 8 141 59 := by
  simp only [ratioOverlap]
  decide

example : (256 : Int) - 148 = 108 := published_adult_contrasts.1
