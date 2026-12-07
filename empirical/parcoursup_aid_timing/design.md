# Run453: Aid status and timing among eventual accepters

This observation bridge uses the exact official 2025 export and metadata pinned
by Run452. It asks a different question: can published margins determine
which group received the offer it eventually accepted earlier? It is not
a model of applying, provider selection, transfer, or eventual enrollment.

Predeclare three disjoint groups *among final accepters* in each formation:
reported aid recipients among new baccalaureate holders (B = acc_brs);
other new baccalaureate holders (N = acc_neobac - acc_brs); and remaining
accepters (O = acc_tot - acc_neobac). Use published cumulative origin
counts at opening, by the bac marker, and by the close of the main phase
(the Run452 marker interpretation). Include all 2025 formation records,
keyed by unique formation ID. Strictly require integer, nonnegative,
nested counts, and that no early total exceeds final acceptances.
Do not read applicant or offer-recipient terminale fields as those exact
cohorts. Do not equate reported aid status to household income.

For each marker compute the sharp lower and upper risk difference
(B early / all B) - (N early / all N) across formation-candidate
acceptances, respecting each formation's published timing total. The
witnesses fill N, O, B and B, O, N respectively, reusing a fixed ordering
across markers to certify joint attainability of the all-lower and all-upper
trajectories. Report their group count vectors, ratios as exact rational
strings, and total published timing counts. Repeat after pooling cells,
discarding formation restrictions, to measure information gained by the
actual row margins. For descriptive support, also count formation-level
bounds wholly above zero, wholly below zero, exactly zero, and including
zero but not singleton; mark formations without both groups as unsupported.
Avoid treating two separately analyzed endpoints as empirical uncertainty
intervals. Any informative sign is conditional on the margins alone.
Reproduce all source data with a separate ingestion/independent arithmetic
check. Formal claims are about count extremality and nested witnesses only.
No defaults, policy calibration, or general claims about regime performance.
