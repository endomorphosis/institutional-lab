import RegionalRecertification

open RegionalRecertification

example : scaledLoss 1 1 = 60*8 ∧ scaledLoss 35 19 = 0 ∧
    scaledLoss 2 1 = -90 := by decide

example : rounded (32596*16773847) 16067928 = 34028 ∧
    rounded (34028*10^10) 3560230 = 95578095 ∧
    rounded (95578095*622016844) (10^10) = 5945119 ∧
    rounded (34028*622016844) 3560230 = 5945118 := by decide
