import SplitCustodyPayments

open SplitCustodyPayments

def splitClose : Close := ⟨some 2, some 1, 1, 2, 3, true⟩
def nextClose : Close := ⟨some 2, some 2, 2, 2, 3, true⟩

example :
    standingPaid .custodianAll 5 splitClose = 2 ∧
    discretionaryPaid .custodianAll 5 splitClose = 3 ∧
    standingPaid .jointAll 5 splitClose = 0 ∧
    discretionaryPaid .jointAll 5 splitClose = 0 ∧
    standingPaid .continuityJoint 5 splitClose = 2 ∧
    discretionaryPaid .continuityJoint 5 splitClose = 0 := by decide

example :
    discretionaryPaid .jointAll (closing .jointAll 5 splitClose) nextClose = 3 ∧
    discretionaryPaid .continuityJoint (closing .continuityJoint 5 splitClose) nextClose = 0 := by decide
