import CountyVolumeBridge

open CountyVolumeBridge

example : ((2*1*3 + 2*2*6 + 2*3*5 : Int)) = (2*(1+2+3))*5 :=
  proportional_counts_cancel 1 2 3 3 6 5 5 2 (by decide)

example : (1*(3-5) + 5*(6-5) + 6*(5-5) : Int) =
    (1-2*1)*(3-5) + (5-2*2)*(6-5) + (6-2*3)*(5-5) :=
  deviations_explain_gap 1 2 3 3 6 5 5 2 1 5 6 (by decide)
