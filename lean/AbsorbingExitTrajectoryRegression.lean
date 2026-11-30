import AbsorbingExitTrajectory
open AbsorbingExitTrajectory

def examplePaths : Paths := ⟨fun _ => 1, fun _ => 2, 3⟩
example : byFive examplePaths 0 = 3 := rfl
example : examplePaths.late 0 = byFive examplePaths 0 - 1 := recover_late examplePaths 0
example : examplePaths.early 0 ≤ byFive examplePaths 0 := cause_monotone examplePaths 0 (by decide)
