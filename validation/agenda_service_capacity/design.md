# Frozen design: agenda access and dated shared service

Base e5e01afe7694c4e407dc774ee4a717f1c37f8d23. Compose the Run 518
potential trace with an explicit downstream dispatcher. Hold the region,
other residents, appointment stock, expiry times and priority rule
fixed across the three agenda arms. A, B and C are jurisdictions,
one resident per jurisdiction, and the same three residents can use
the same operator. Only A needs the new policy. B and C are already
authorized for the otherwise identical one-appointment service.

- A enters the service window on the potential service day from Run 518
  (no congestion in that baseline); here that is an earliest eligibility
  date, **not** a delivery. B opens on day 3, C on day 5. Their windows are
  inclusive. A remains in the queue until served or its deadline expires.
  Keep A's full legislative and eligibility trace even if no slot is
  reachable in its window.
- Public slots: one or two on day 3, one on day 5 and one on day 6.
  No appointments other days; unused slots perish. At each date
  dispatch up to the number of slots among eligible unserved people.
  Appointments succeed if assigned, there is no reservation or transfer.
  Compare standing priority with earliest deadline first. Use the same
  standing order to break deadline ties, varying A-before-B or B-before-A
  in both rules. C is last in standing order. Rank never depends on arm.
- Cross Yes positions 2/3, operational readiness off/on, A deadline 4/5/6,
  B deadline 4/5, day-3 capacity 1/2, rule, and standing order. C expires
  on day 6. Keep 192 worlds and 576 arm cells, all three resident
  appointments, each dated queue and unused slot count. Separately count
  the maximum possible completed appointments by enumerating every
  feasible assignment using the same physical capacity and windows,
  retaining their number (including the empty allocation) and max
  attainment count. This is a finite allocation envelope with perfect
  knowledge, not the policy behavior or a welfare objective. Compare
  all three arm pairs by signed change in A completion, B+C completion,
  actual region total and possible region total, and preserve the
  joint signs for central versus executable. Later vs earlier means
  missing service ranks after every modeled day.
- Hand controls with three Yes and ready, scarce day 3 and A-first:
  (A,B deadlines) (5,4) under standing priority gives A3/C5 and
  B3/A5/C6 under executable override. Same assignment possibilities
  for the regional maximum of three in both; without a queue rule the
  early eligibility gain cannot reduce the feasible set. With earliest
  deadline priority, (5,4) gives B3/A5/C6 in both. At (4,4),
  central gives A3/C5, executable cannot serve A and gives B3/C5;
  both actually serve two, though incidence changes. At (4,5),
  central gives A3/B5/C6 while executable can only give B3/C5:
  here earlier eligibility increases both actual and possible totals.
  Two day-3 slots remove the single day-3 conflict in (5,4);
  reversing standing order also removes that loss. Turning readiness
  off prevents A from entering but does not stop passage or disrupt
  either baseline resident. The nominal bypass qualifies at three
  Yes but creates no new eligible person.

Three jurisdictions are not three distinct empirical regimes. No pilot
success rates, staffing supply response, strategic priority, effort,
withdrawal, rights to exit, demand response, price or welfare weights.
An observed release or aggregate dispatch is not a usable appointment.
The H.R. 82 audit motivates separate stamps only: it identifies none of
these intake times, appointment calendars, household deadlines or gates.
