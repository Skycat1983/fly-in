# SCH Simultaneous projection reservations and pruning

Read: Simulator._choose_moves/traverse_routes in [simulator.py](../../../simulator.py),
[learning 09](../../learning/09-scheduling.md), [edge tests](../../../tests/test_edge_cases.py).
Evaluation links: Occupancy, Connection capacity, Conflict resolution, Edge cases.
Use explicit turn-start positions and assigned routes for every trace.

### SCH-E01 — Easy · phases
**Ask:** Name the four phases of one simulation turn.
**Listen for:** Propose from one state; choose compatible moves; apply accepted
moves; record one line sorted by ID. Printed token order is not physical movement
order. Rejected proposals wait without output tokens.
**Probe:** Why must output happen after acceptance rather than at proposal time?

### SCH-E02 — Easy · counts
**Ask:** What is the projected hub-slot count, and how is it different from
physical occupancy while a drone is in transit?
**Listen for:** Current Hub occupants plus existing reservations minus accepted
departures plus new commitments. Pending arrivals reserve destination slots;
physical occupant is still on Connection. Required arrival replaces a reservation
rather than consuming a second slot.
**Probe:** Are start/end limits handled by setting a very large integer?

### SCH-E03 — Easy · connection use
**Ask:** Can two drones traverse one capacity-one connection in opposite directions
in the same turn?
**Listen for:** No; capacity is shared across direction. High hub capacities do
not increase link capacity. Both entering transit and completing arrival count
as using their restricted link in this implementation.
**Probe:** What capacity is needed for a simultaneous two-drone swap?

### SCH-M01 — Medium · worked trace
**Ask:** A and B each hold one drone and have capacity one; their link has capacity
two. Both drones want to swap. Predict projected counts and acceptance.
**Listen for:** For each hub 1-1+1=1; link use2 fits; both accepted. Starting with
all proposals allows mutual departures to free space. A sequential old-occupancy
check wrongly rejects both.
**Probe:** Lower link capacity to one with no alternative exits. Is waiting alone a solution?

### SCH-M02 — Medium · mutation
**Ask:** Stop recomputing counts after removing a conflicting proposal. What new
conflict can be missed?
**Listen for:** Removing a departure restores its source occupancy, possibly
invalidating an accepted incoming move into that source. Provide a chain where
tail congestion forces an upstream removal. Independent replay should catch
final hub overflow; do not conflate pending and actual occupancy.
**Probe:** What invariant must hold when _choose_moves returns?

### SCH-M03 — Medium · priority and termination
**Ask:** Explain (not required, -route_index, drone_id) and why the removal loop ends.
**Listen for:** Required first, farther route progress next, lower ID last tie;
remove from least-preferred conflicting optional end. Every failed pass removes
one candidate, so at most D removals. Required-only inconsistency raises, empty
accepted set becomes stuck-schedule error.
**Probe:** Is route_index a comparable estimate of remaining travel time on unequal routes?

### SCH-A01 — Advanced · mutation
**Ask:** Count a mandatory restricted arrival as a new commitment in addition
to its existing reservation. Predict a capacity-one arrival.
**Listen for:** Double-count destination slot, incorrectly report overcapacity;
mandatory move cannot be removed, causing failure despite a valid arrival.
Use one restricted drone to isolate it from fleet contention.
**Probe:** Why does clearing only the runtime pending field later not fix the projection?

### SCH-A02 — Advanced · optimality critique
**Ask:** Does deterministic conflict pruning maximize the number of simultaneous
moves or minimize total completion time? Defend your answer.
**Listen for:** Neither is proven; locally prioritized removals may discard
better combinations and there is no backtracking. Validity of returned set is
a separate claim. Explain complexity/clarity tradeoff and propose measurable
alternatives without declaring heuristic behavior incorrect by itself.
**Probe:** Would maximum moves this turn necessarily minimize all-drone completion time?

### SCH-A03 — Advanced · change design
**Ask:** Permit a drone to reserve a restricted destination expected to become
free next turn, even when currently full. What new reasoning is required?
**Listen for:** Time-indexed reservations and guaranteed future departures, not
just optimistic predictions. Handle those departures being canceled and prevent
mandatory arrival conflict. Current conservative combined count avoids that
commitment risk. Validator and tests need agreed timing semantics.
**Probe:** What counterexample breaks a policy that merely assumes the occupant will leave?
