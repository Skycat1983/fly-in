# Worked traces: explain the state, not just the output

These six exercises connect the [question bank](README.md#question-bank) to
concrete execution. The examiner should present **Setup and prompt** first and
keep the answer discussion hidden until the learner has attempted it. Tables
describe the current implementation; they are not a promise about a future
revision. Check [simulator.py](../../simulator.py) and
[route_finder.py](../../route_finder.py) before using them.

For voice, introduce names slowly and ask for one turn or one heap removal at
a time. Let the learner maintain a small written table. Working memory is not
the concept being assessed. A useful answer gives a state transition, the rule
that permits it, and a way to verify it.

## WT-01 — A normal pipeline with two drones

**Setup and prompt:** Use [the supplied linear map](../../maps/easy/01_linear_path.txt).
Both drones follow start → waypoint1 → waypoint2 → goal. Intermediate hubs and
links have capacity one. Predict each movement line. Can drone two enter a hub
in the same turn that drone one leaves it?

**Answer discussion:**

| Turn | Movement line | D1 after turn | D2 after turn |
| --- | --- | --- | --- |
| 0 | No movement line | start | start |
| 1 | `D1-waypoint1` | waypoint1 | start |
| 2 | `D1-waypoint2 D2-waypoint1` | waypoint2 | waypoint1 |
| 3 | `D1-goal D2-waypoint2` | goal | waypoint2 |
| 4 | `D2-goal` | goal | goal |

At turn one the two proposals compete for both the same link and waypoint1.
Both have route index zero, so lower ID wins. At turn two waypoint1's projected
occupancy is 1 current − 1 departure + 1 arrival = 1. The moves use different
links. They are accepted together. Updating D1 before D2 during application
does not make this a sequential physical simulation: the whole accepted set
was already decided from the same starting state.

By turn three D1 is delivered. At turn four it returns no proposal; it is not
printed again. D2's missing token in turn one means waiting, not disappearance.
The renderer may show turn zero, but the movement protocol does not print it.

**Easy:** Why are there four turns rather than six? **Medium:** Give the route
index of each drone after turn two: D1=2, D2=1. **Advanced:** For a simple chain
of L normal edges, capacity one everywhere, and D drones, justify L+D−1 turns
under this pipeline. State that restricted entries, different capacities, and
shared branches invalidate those simple assumptions.

**Check:** Generate with `python3 main.py maps/easy/01_linear_path.txt`, then
replay with `ScheduleValidator`. For the live task, the start–waypoint1 link
usage is 1,1,0,0 even though no drone ends a normal turn on that link.

## WT-02 — Restricted movement separates location from intention

**Setup and prompt:** Use [the one-drone restricted example](../../examples/one_drone_restricted.txt).
The route is start → restricted → goal. Predict location, route_index,
in_transit_to, and output after each turn. Which proposal is mandatory?

**Answer discussion:**

| End of turn | location | route_index | in_transit_to | Movement token |
| --- | --- | ---: | --- | --- |
| 0 | Hub start | 0 | None | None |
| 1 | Connection start–restricted | 0 | Hub restricted | `D1-start-restricted` |
| 2 | Hub restricted | 1 | None | `D1-restricted` |
| 3 | Hub goal | 2 | None | `D1-goal` |

The first move reserves restricted's slot without physically occupying that
hub. The route index remains at the source because the route step has not
finished. At the next proposal, the pending target is checked before ordinary
route progression. The arrival is `required=True`: it must complete the
second half of the move, not wait for a convenient later turn.

At turn two the scheduler initially counts the existing reservation. It does
not add a second commitment for the required arrival. On application the
location becomes the hub and pending becomes None. The commitment becomes
physical occupancy; it does not consume two slots.

**Easy:** Where is the drone after turn one? **Medium:** Why would incrementing
route_index on both entry and arrival be wrong? **Advanced:** Define the state
needed for a three-turn entry cost. An explicit remaining-transit counter or
arrival time would replace the current fixed two-stage assumption, and replay,
rendering, link occupancy, and reservation rules would all need review.

**Check:** The entry link is used in turns one AND two. Counting only final
Connection locations gives 1,0,0, which is not the required usage count 1,1,0.
Physical occupancy of restricted is 0,1,0. This distinction matters in LC-01.

## WT-03 — Two incoming links still share one destination

**Setup and prompt:** Start with the fixture in
`SchedulingEdgeTests.test_competing_restricted_arrivals_reserve_destination`
in [test_edge_cases.py](../../tests/test_edge_cases.py). D1 takes
start → a → restricted → end; D2 takes start → b → restricted → end.
All regular capacities and link capacities are one. Predict six turns and
explain why different entry links do not allow simultaneous restricted entries.

**Answer discussion:**

| Turn | Movement line | restricted physical occupants after turn | Reservations after turn |
| --- | --- | ---: | ---: |
| 1 | `D1-a D2-b` | 0 | 0 |
| 2 | `D1-a-restricted` | 0 | 1 |
| 3 | `D1-restricted` | 1 | 0 |
| 4 | `D1-end D2-b-restricted` | 0 | 1 |
| 5 | `D2-restricted` | 1 | 0 |
| 6 | `D2-end` | 0 | 0 |

Turn two's conflict is the destination commitment, not a shared link. Both
proposals would reserve restricted, so D2 loses the equal-progress ID tie.
On turn three D1's required arrival already owns its slot. D2 still cannot
reserve another. Turn four is different: D1's accepted departure frees the
slot, allowing D2 to enter transit in the same turn. No future departure is
merely assumed; that departure belongs to the accepted set being checked.

**Easy:** Why does D2 wait? **Medium:** Explain turn three using both physical
and reserved counts. **Advanced:** Could a less conservative scheduler allow
D2 to begin transit while restricted is occupied if D1 is expected to leave
next turn? Discuss guaranteed future departures and cancellation; the current
scheduler does not make that time-indexed promise. Do not claim every schedule
rejected by this conservative policy violates the independent validator.

## WT-04 — A swap demonstrates simultaneous capacity

**Setup and prompt:** Use normal hubs a and b, each capacity one. After turn
one, D1 occupies a and D2 occupies b. Assigned routes continue a→b→end and
b→a→end. Their common a–b link has capacity two. Predict the swap. Then change
only the link capacity to one.

**Answer discussion:** With capacity two, projected a and b counts each equal
1−1+1=1. Link use is two, shared across directions. Both moves are accepted;
the complete schedule is `D1-a D2-b`, `D1-b D2-a`, `D1-end D2-end` when each
start/end link has capacity one. Token order does not determine who moves first.

With link capacity one and hub capacities still one, the initial pair exceeds
the link limit. At equal route progress, D2 is removed. Recomputing then finds
b would contain its waiting D2 plus arriving D1. D1 must also be removed. The
empty accepted set causes the stuck-schedule ValueError. Repeated waiting will
not change this state under these assigned routes.

Now change both hub capacities to two while leaving the link capacity one.
D1 can move into occupied b; D2 waits. Next turn D1 can leave for end while D2
crosses back to a, followed by D2's final arrival. Completion takes four turns.
Hub and link limits constrain different resources.

**Easy:** How many link slots does a swap need? **Medium:** Explain the two
removals in the impossible case. **Advanced:** Why may FleetPlanner still return
a valid shared-route result after a spread trial gets stuck? The candidate
assignment is abandoned; the topology itself need not be disconnected.

**Check:** The opposing-moves and conflicting-spread tests in
[test_edge_cases.py](../../tests/test_edge_cases.py) distinguish these cases.

## WT-05 — Cancellation can propagate upstream

**Setup and prompt:** Consider a valid turn-start state with D1 at a, D2 at b,
D3 at d, and D4 at c. Each has route_index=1 and no pending arrival. All hubs
below are normal with capacity one; x is empty. Proposals are D1:a→b,
D2:b→c, D3:d→x, D4:c→x. All four links have capacity one. Predict pruning.
This is a local selection exercise, not a complete output schedule.

**Answer discussion:**

| Tentative set | First relevant violated hub | Removal |
| --- | --- | --- |
| D1, D2, D3, D4 | x receives two drones | D4, the worse-priority incoming move |
| D1, D2, D3 | c keeps D4 and receives D2 | D2 |
| D1, D3 | b keeps D2 and receives D1 | D1 |
| D3 | None | Return D3 only |

Removing D4 restores occupancy at its source c. Removing D2 then restores
occupancy at b. The initial projections are no longer valid after each removal.
This is why the `while accepted` loop rebuilds counts from current drones and
the remaining tentative moves. It does not just decrement a conflict counter
for the rejected destination.

**Easy:** Which drone wins x? **Medium:** Why does D1 eventually wait despite
not targeting x? **Advanced:** What does this prove about termination, and what
does it NOT prove about optimality? At least one optional proposal disappears
per unsuccessful pass, so selection terminates. This does not prove the
chosen subset or whole-fleet schedule is optimal. Choosing D4 instead of D3
in this particular state would allow D1, D2, D4 to move, illustrating that
local ID preference does not maximize moves this turn.

**Check:** Build the named turn-start state with Drone objects and call
`Simulator._choose_moves`; this private-method probe is appropriate for tracing
selection. Separately use public traversal and independent replay for
end-to-end correctness. Do not feed this fragment to the validator as though
all four drones had started at a/b/c/d in the input map.

## WT-06 — Priority preference is a secondary objective

**Setup and prompt:** Normal start and end connect through two disjoint
two-edge branches: start→a→end and start→z→end. a is normal; z is priority.
All costs are destination-entry costs. Both branches take two turns. Trace
heap removals and reconstruct the selected route.

**Answer discussion:** Starting state is distance[start]=0, all other distances
infinity, and all priority counts zero. Popping start discovers a with heap key
(1,0,"a") and z with (1,−1,"z"). z is popped first despite its later name.
It discovers end with key (2,−1,"end") and previous[end]="z". a is then popped:
its proposed end score (2,0) is worse than (2,−1), so no replacement occurs.
Popping end finishes the search. Following previous backward gives end,z,start;
reversing produces start,z,end.

Make z restricted instead: its entry cost becomes two and it contributes no
priority preference. The normal branch wins with total time two versus three.
Adding priority hubs must never compensate for a larger primary time score.

**Easy:** Why is the priority count negated? **Medium:** Which score comparisons
must stay consistent if the secondary criterion changes? **Advanced:** Why can
an apparently negative secondary increment still support this search? Every
allowed edge increases primary time strictly, so the lexicographic edge score
is positive. State the assumptions before extending that argument to zero-time
or negative-time edges, which this implementation does not support.

**Check:** Use `find_shortest_path()` and inspect distances/priority_counts/
previous. Names resolve otherwise equal heap keys; they must not override the
priority objective. Excluding either link of the z branch exposes the a branch.
Candidate deduplication should retain that alternative once, not twice.
