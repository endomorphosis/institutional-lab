import SuccessionStakeReplay

namespace SuccessionStakeReplayRegression

set_option maxRecDepth 4096

-- 716 accession reigns, cap 45: observed lower survivors, conservative
-- upper survivors and known close-family departures before each tail bin.
def lo : List Nat :=
  [683, 637, 614, 577, 551, 532, 505, 482, 459, 445, 419, 406, 387, 370, 361, 349, 333, 316, 309, 298, 286, 270, 255, 245, 231, 213, 205, 192, 185, 173, 161, 148, 136, 128, 122, 109, 97, 85, 73, 65, 60, 58, 51, 43]
def hi : List Nat :=
  [689, 643, 620, 586, 560, 542, 515, 492, 469, 455, 429, 417, 398, 381, 372, 360, 344, 327, 320, 309, 297, 281, 266, 256, 242, 224, 216, 203, 196, 184, 172, 159, 147, 140, 134, 121, 110, 98, 86, 79, 74, 72, 65, 57]
def stake : List Nat :=
  [12, 30, 41, 55, 69, 79, 95, 109, 122, 131, 149, 158, 173, 183, 189, 196, 209, 224, 230, 240, 250, 263, 273, 280, 290, 303, 309, 320, 326, 336, 347, 357, 367, 374, 379, 390, 400, 410, 420, 425, 429, 431, 436, 444]

def weighted (t : Nat) : List Nat → Nat
  | [] => 0
  | n :: ns => n * 99^t * 100^(44-t) + weighted (t+1) ns

def firstGap : Nat := 4234773515840 * 51551971875
def tailGap : Nat := 3777555746459333 * 10000000
def gain : Nat := 1600000 * 10000000 * 51551971875

-- Common denominator includes 100 for integer percentage retention.
def costNum (baseline : List Nat) (percent : Nat) : Nat :=
  100 * (716 * firstGap * 100^44 + tailGap * weighted 1 baseline) +
    percent * tailGap * weighted 1 stake

def gainNum : Nat := 100 * 716 * gain * 100^44

example : lo.length = 44 ∧ hi.length = 44 ∧ stake.length = 44 := by decide
example : costNum hi 0 < gainNum := by decide
example : costNum lo 4 < gainNum ∧ gainNum < costNum hi 4 := by decide
example : gainNum < costNum lo 7 := by decide

end SuccessionStakeReplayRegression
