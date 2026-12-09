import HouseDischargeExecution
open HouseDischargeExecution

example : evaluate { ordinaryWitness with calendarEntered := false } = .missingCalendar := by decide
example : evaluate { ordinaryWitness with elapsedLegislativeDays := 6 } = .immatureCalendar := by decide
example : evaluate { ordinaryWitness with qualifiedNotice := false } = .ineligibleNotice := by decide
example : evaluate { ordinaryWitness with designated := false } = .missingDesignation := by decide
example : evaluate { ordinaryWitness with offset := 0 } = .outsideNoticeWindow := by decide
example : evaluate { ordinaryWitness with offset := 2 } = .completed := by decide
example : evaluate { ordinaryWitness with offset := 3 } = .outsideNoticeWindow := by decide
example : evaluate { ordinaryWitness with dischargePass := false } = .dischargeFailed := by decide
example : evaluate { ordinaryWitness with specialRulePass := false } = .specialRuleFailed := by decide
example : evaluate { ordinaryWitness with billPass := false } = .billFailed := by decide
example : ¬ Majority 0 0 := by decide
example : ¬ Majority 100 100 := by decide
