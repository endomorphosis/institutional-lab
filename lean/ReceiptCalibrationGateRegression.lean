import ReceiptCalibrationGate

open ReceiptCalibrationGate in
example : descriptive .published [some 4, none] [some 4, none] = false := by decide

open ReceiptCalibrationGate in
example : descriptive .published [some 4, some 2] [some 4, some 2] = true ∧
    descriptive .conditionalBound [some 4, some 2] [some 4, some 2] = false := by decide

open ReceiptCalibrationGate in
example : descriptive .published [some 4, some 2] [some 4, some 3] = false := by decide
