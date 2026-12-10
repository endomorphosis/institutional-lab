import AgendaServiceCapacity

open AgendaServiceCapacity

example : (standingUnit .central 5 4).length < (standingUnit .executable 5 4).length := by decide
example : (standingUnit .central 4 4).length = (standingUnit .executable 4 4).length := by decide
example : (standingUnit .central 4 5).length > (standingUnit .executable 4 5).length := by decide
example : standingUnit .nominal 5 4 = [(1, 3), (2, 5)] := by decide
example : weaklyEarlier (readyDate .central 3 true) (readyDate .executable 3 true) :=
  central_weakly_earlier 3 (by decide)
