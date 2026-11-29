import SuccessorClock

namespace SuccessorClockRegression

set_option maxRecDepth 4096

-- Independent period counts from the accession and terminal CSVs.
-- Two baseline counts and two additional successor-exposure counts.
def baseLower : List Nat :=
  [683, 637, 614, 577, 551, 532, 505, 482, 459, 445, 419, 406, 387, 370, 361, 349, 333, 316, 309, 298, 286, 270, 255, 245, 231, 213, 205, 192, 185, 173, 161, 148, 136, 128, 122, 109, 97, 85, 73, 65, 60, 58, 51, 43]
def baseUpper : List Nat :=
  [689, 643, 620, 586, 560, 542, 515, 492, 469, 455, 429, 417, 398, 381, 372, 360, 344, 327, 320, 309, 297, 281, 266, 256, 242, 224, 216, 203, 196, 184, 172, 159, 147, 140, 134, 121, 110, 98, 86, 79, 74, 72, 65, 57]
def stakeLower : List Nat :=
  [12, 27, 34, 44, 56, 64, 76, 85, 92, 93, 108, 114, 119, 125, 123, 124, 135, 140, 142, 150, 153, 154, 159, 163, 170, 176, 180, 184, 180, 183, 192, 193, 192, 191, 191, 193, 187, 186, 187, 185, 178, 173, 169, 169]
def stakeUpper : List Nat :=
  [12, 27, 35, 45, 57, 65, 77, 86, 93, 94, 109, 115, 121, 127, 125, 126, 137, 142, 145, 153, 156, 159, 164, 168, 175, 181, 186, 190, 186, 191, 200, 202, 201, 200, 200, 202, 197, 198, 200, 198, 191, 187, 183, 183]

def weighted (t : Nat) : List Nat → Nat
  | [] => 0
  | n :: ns => n * 99^t * 100^(44-t) + weighted (t+1) ns

def firstGap : Nat := 4234773515840 * 51551971875
def tailGap : Nat := 3777555746459333 * 10000000
def gain : Nat := 1600000 * 10000000 * 51551971875

def costNum (base stake : List Nat) (share : Nat) : Nat :=
  100 * (716 * firstGap * 100^44 + tailGap * weighted 1 base) +
    share * tailGap * weighted 1 stake

def gainNum : Nat := 100 * 716 * gain * 100^44

example : costNum baseLower stakeLower 7 < gainNum := by decide
example : gainNum < costNum baseUpper stakeUpper 7 := by decide
example : gainNum < costNum baseLower stakeLower 12 := by decide

-- Independent code-zero lower clock counts, on the same calendar bins.
def otherLower : List Nat :=
  [14, 32, 38, 51, 56, 58, 64, 66, 69, 67, 70, 67, 62, 60, 60, 59, 60, 59, 56, 56, 55, 53, 56, 54, 54, 54, 55, 54, 53, 49, 47, 47, 45, 44, 45, 44, 43, 43, 42, 43, 39, 35, 34, 33]

-- At nine percent, modeled family-only loss straddles the gain.
example : costNum baseLower stakeLower 9 < gainNum := by decide
example : gainNum < costNum baseUpper stakeUpper 9 := by decide
-- With that same share on both terminal strata, the lower endpoint clears it.
example : gainNum < costNum baseLower stakeLower 9 + 9 * tailGap * weighted 1 otherLower :=
  by decide

end SuccessorClockRegression
