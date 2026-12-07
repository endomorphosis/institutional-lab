# Historical NHS transfer choice and preserved queue position | frozen design

Use official 2023–24 NHS source records for distinct stages only:
a historical Sussex announcement on opt-in and keeping prior queue rank
if no alternative is agreed within eight weeks, UHN board's reported
200 opt-ins for alternative provision, and Humber & North Yorkshire
annual report's more than 200 patients moved jointly through mutual
aid and national patient-initiated digital mutual aid. These are
different scopes/units, not linked stages of one cohort, and not a
number of treatments completed. Do not divide their counts or impute
a channel-specific realized transfer. Do not give modern NHS advice.
NHS transfers concern treatment timing and suitability; our synthetic
generalized cost includes travel/burden, not just clinical delay.

One patient with a staying option normalized to zero change in
generalized cost. Before observing a match, may request a search at
fixed cost C, or stay. Search yields fast alternative with gain G
(probability f), an alternative earlier in nominal booking but with
higher weighted travel burden, net loss D (probability b), or no
suitable alternative (probability 1−f−b). Conditional on requesting,
patient takes the alternative only if strictly better than fallback.
Compare protected fallback (cost 0) with a hypothetical release-on-
request losing priority (fallback cost L≥0). Alternative opportunities
and search cost are identical, no further displacement, local queue
changes or strategic provider. Request only if expected improvement
over staying is strictly positive; preserve exact ties as stay.
'Moved' is a model choice conditional on offer, not delivered treatment.
Record both total expected move and moves to alternatives that strictly
beat the original base generalized cost. Earlier nominal appointments
need not make those two quantities equal.

Grid nFast,nBurden integers ≥0 with sum≤4, probability each /4;
L=0,1,3,6; C=0,1/2,1,2; G=2,4,8; D=0,1,3,6. Precommit all
2,880 paired cases and both arms. Monotonicity predicted: protection
weakly expands requests and gains, but realized moves can go either
way because giving up queue position can induce an onerous transfer
among people who still request. For example f=b=1/4, G=8, D=1,
L=2 is diagnostic though the grid uses L=3; select worked rows using
L=3 and declared grid only. If cost exceeds released search expected
gain but is below the protected gain, only protected requests.
Independently verify entire grid via literal event and action
enumeration and source pages. Lean proves conditional bounds and
worked arithmetic, not that source counts evidence benefit, actual
delivery, or political regime ranking. No engine/default changes.
