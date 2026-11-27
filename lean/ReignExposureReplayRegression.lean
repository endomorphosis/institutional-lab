import ReignExposureReplay

namespace ReignExposureReplayRegression

set_option maxRecDepth 4096

-- Tail-period survivors in every upper completion at the 45-bin cap.
def actualUpperSurvivors : List Nat :=
  [689, 643, 620, 586, 560, 542, 515, 492, 469, 455, 429, 417, 398, 381, 372, 360, 344, 327, 320, 309, 297, 281, 266, 256, 242, 224, 216, 203, 196, 184, 172, 159, 147, 140, 134, 121, 110, 98, 86, 79, 74, 72, 65, 57]

-- Lower observed-duration sum is 13340 bins for 716 reigns.
-- A same-mean law mixes 18 bins (264 reigns) and 19 bins (452).
def meanOnlyLowerSurvivors : List Nat :=
  List.replicate 17 716 ++ [452]

def weighted (t : Nat) : List Nat → Nat
  | [] => 0
  | n :: ns => n * 99^t * 100^(44-t) + weighted (t+1) ns

def firstGap : Nat := 4234773515840 * 51551971875
def tailGap : Nat := 3777555746459333 * 10000000
def gain : Nat := 1600000 * 10000000 * 51551971875

def lossNum (counts : List Nat) : Nat :=
  716 * firstGap * 100^44 + tailGap * weighted 1 counts

def gainNum : Nat := 716 * gain * 100^44

example : actualUpperSurvivors.length = 44 := by decide
example : 264 * 18 + 452 * 19 = 13340 ∧ 264 + 452 = 716 := by decide
example : lossNum actualUpperSurvivors < gainNum := by decide
example : gainNum < lossNum meanOnlyLowerSurvivors := by decide

end ReignExposureReplayRegression
