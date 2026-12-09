import SenateAuthorityBasis
open SenateAuthorityBasis

def ca : Seat := ⟨exampleWindow, 1, some 10⟩
def nj : Seat := ⟨exampleWindow, 2, none⟩
def ne : Seat := ⟨exampleWindow, 3, some 0⟩

example : basisAt ca 9 = some .appointed ∧ basisAt ca 10 = some .elected := by decide
example : observer ca 9 = some 1 ∧ observer ca 10 = some 1 := by decide
example : basisAt nj 24 = some .appointed ∧ basisAt ne 24 = some .elected := by decide
example : observer ca 25 = none ∧ observer nj 25 = none ∧ observer ne 25 = none := by decide
example : exposure exampleWindow (some 17) = (17,8) := by decide
example : exposure exampleWindow (some 99) = exposure exampleWindow none := by decide
example : exposure ⟨10,20,by decide⟩ (some 5) = (0,10) := by decide
