import RestatementRecovery

open RestatementRecovery

example : excess (.pending true) = none := rfl
example : excess .noRecoveryRequired = some 0 := rfl
example : reportedRecovered (.quantified 28987) = none := rfl
example : reportedRecovered (.reportedFull 162620) = some 162621 := rfl

private def oldCase : CaseKey := ⟨1169445, 0⟩
private def newCase : CaseKey := ⟨1169445, 376⟩
private def oldObs : Observation := ⟨oldCase, 409, .reportedFull 162620⟩
private def newObs : Observation := ⟨newCase, 409, .quantified 28987⟩

example : (visible newCase 409 [oldObs, newObs]).map
    (fun o => reportedRecovered o.evidence) = [none] := by decide
example : (visible newCase 408 [oldObs, newObs]).length = 0 := by decide
