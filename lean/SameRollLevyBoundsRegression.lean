import SameRollLevyBounds

open SameRollLevyBounds

-- Same gross and current imposed totals; different old normalized totals.
def uniform : List Parcel := [⟨120, 64, 96⟩]
def extreme : List Parcel := [⟨64, 64, 96⟩, ⟨56, 0, 0⟩]
example : total Parcel.gross uniform = total Parcel.gross extreme := by decide
example : total current uniform = total current extreme := by decide
example : total old uniform = 96 ∧ total old extreme = 64 := by decide
-- A cap relaxation can reach the uncompressed old gross.
example : old ⟨120, 100, 150⟩ = 120 := by decide
