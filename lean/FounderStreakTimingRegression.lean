import FounderStreakTiming

open FounderStreakTiming

example : cutoffScore [(0,0),(0,0),(1,1),(-4,0),(-9,0),(-19,0),(-44,0)] = 1 := by decide
example : cutoffScore [(0,0),(0,0),(1,0),(-4,0),(-9,0),(-19,0),(-44,1)] = -75 := by decide
example : cutoffScore [(0,0),(0,0),(1,0),(-9,0),(-14,1),(16,0),(28,0)] = -22 := by decide
example : cutoffScore [(0,0),(0,0),(1,0),(-9,0),(-14,0),(16,0),(28,1)] = 22 := by decide
