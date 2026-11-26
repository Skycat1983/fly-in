# DRN Drone state transitions and restricted transit

Read: Drone/MoveProposal in [simulator.py](../../../simulator.py),
[learning 07](../../learning/07-one-drone.md), [learning 08](../../learning/08-restricted-transit.md).
Evaluation links: Movement costs, Simulation ends correctly, Conflict resolution.
Tests: test_drone.py and restricted cases in test_simulator.py.

### DRN-E01 — Easy · state
**Ask:** Name the changing fields of a Drone and explain what route_index measures.
**Listen for:** location, route_index, in_transit_to; ID/Graph reference remain
stable. Index identifies the last reached hub along the supplied route, not
elapsed turns or a counter incremented during every wait.
**Probe:** Does route_index change on entering a restricted connection?

### DRN-E02 — Easy · proposal boundary
**Ask:** What differs between propose_move and apply_move?
**Listen for:** Proposal describes possible new state and used resource without
mutating the Drone. Application changes state after acceptance. Fleet scheduling
needs all proposals derived from the same turn-start state.
**Probe:** Call propose_move twice without applying: should the drone advance?

### DRN-E03 — Easy · output
**Ask:** Explain the three output lines of the one-drone restricted example.
**Listen for:** D1-start-restricted: on connection; D1-restricted: mandatory
arrival; D1-goal: delivery. Arrival clears pending destination and advances index.
No additional token after delivery.
**Probe:** Which line consumes the second turn of restricted travel?

### DRN-M01 — Medium · state trace
**Ask:** After the first restricted entry, list location type, index, pending
hub, and next proposal's required flag.
**Listen for:** Connection, source index unchanged, restricted Hub pending,
required True on the next arrival. Proposal destination becomes Hub while its
connection field still identifies the occupied link.
**Probe:** Why does a proposal need both destination and connection fields?

### DRN-M02 — Medium · mutation
**Ask:** Increment the route index when entering transit but leave arrival's
increment unchanged. Predict the restricted-example failure.
**Listen for:** Arrival increments twice overall, making index indicate goal while
location is restricted; next proposal may terminate early. Independent replay
rejects incomplete delivery. Trace actual route length rather than claiming a
single universal exception type on every map.
**Probe:** Which test should assert both output and final delivery?

### DRN-M03 — Medium · mutation
**Ask:** Remove the branch that handles in_transit_to before normal next-step logic.
**Listen for:** A drone on a connection is treated as if still making an ordinary
route step; it may re-propose transit rather than mandatory arrival, violating
timing and pending state. Use the restricted fixture; do not expect normal-only
maps to expose the defect.
**Probe:** What validator error would reveal an extra transit turn?

### DRN-A01 — Advanced · design change
**Ask:** Make restricted transit last three turns. Why isn't changing its route
cost from 2 to 3 enough?
**Listen for:** Need remaining-duration state/transitions, output for multiple
connection turns, link occupancy throughout, reservations, arrival rule,
validator and renderer updates, tests and benchmark interpretation. Current
next-turn arrival is a two-turn-specific contract.
**Probe:** How would you prevent cancellation while halfway through transit?

### DRN-A02 — Advanced · invariants
**Ask:** Can in_transit_to be set while location is a Hub? How should that be handled?
**Listen for:** It violates the modeled transit invariant; propose_move raises
ValueError when pending transit lacks Connection location. Typed union alone
cannot relate two fields. Consider a discriminated state object to encode valid
combinations if complexity grows.
**Probe:** What are tradeoffs of separate AtHub/InTransit dataclasses?

### DRN-A03 — Advanced · testing boundary
**Ask:** Why not use move_one_turn for every drone in the fleet loop?
**Listen for:** It immediately proposes/applies one isolated move, bypassing
collective capacity selection and same-state proposals. It is useful for unit
behavior, not simultaneous resource arbitration. Separate individual legality
from fleet feasibility.
**Probe:** Construct two valid individual moves into one capacity-one hub.
