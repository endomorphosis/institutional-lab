import AuditExportUnits

open AuditExportUnits

example : extraRows [1, 4, 2] = 4 := by decide
example : [1, 4, 2].sum = 3 + extraRows [1, 4, 2] := by decide
