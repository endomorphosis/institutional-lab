import SuccessionAssignment
open SuccessionAssignment

def enactedSample : List Turnover :=
  [⟨true,true,false⟩, ⟨true,true,false⟩, ⟨true,true,true⟩, ⟨true,false,false⟩]
def controlSample : List Turnover :=
  [⟨false,false,false⟩, ⟨false,false,false⟩, ⟨false,false,true⟩, ⟨false,false,false⟩]

example : (enactedSample.length, depositions enactedSample) =
    (controlSample.length, depositions controlSample) := by decide
example : ((enactedSample.filter confirmed).length, depositions (enactedSample.filter confirmed)) =
    (2,0) := by decide
