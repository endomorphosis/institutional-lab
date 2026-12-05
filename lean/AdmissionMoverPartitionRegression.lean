import AdmissionMoverPartition

open AdmissionMoverPartition

-- The exact archived pooled vote decomposition, in founder counts.
def nT : MoverBuckets := ⟨149, 1, 105⟩
def nW : MoverBuckets := ⟨156, 2, 105⟩
def cT : MoverBuckets := ⟨100, 7, 106⟩
def cW : MoverBuckets := ⟨102, 9, 100⟩

example : project distinct nT nW cT cW = 10 := by decide
example : project MoverBuckets.away nT nW cT cW = 5 := by decide
example : project MoverBuckets.home nT nW cT cW = -1 := by decide
example : project MoverBuckets.nonclosing nT nW cT cW = 6 := by decide
