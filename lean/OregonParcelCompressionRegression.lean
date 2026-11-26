import OregonParcelCompression

open OregonParcelCompression

example : jointCharge 160 120 + jointCharge 160 120 =
    jointCharge 120 120 + jointCharge 200 120 := by decide

example : (jointCharge 160 180 + jointCharge 160 180) - 240 = 80 := by decide
example : (jointCharge 120 180 + jointCharge 200 180) - 240 = 60 := by decide

-- $120 fully binding in both states, scaled in thirds of a dollar.
example : netIncrease 240 280 120 80 = 0 := by decide
