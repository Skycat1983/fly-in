# FLT Alternative routes assignment and fallback

Read: find_candidate_paths in [route_finder.py](../../../route_finder.py),
[fleet_planner.py](../../../fleet_planner.py), [learning 10](../../learning/10-fleet-planning.md).
Evaluation links: Valid path, Simple scenarios, Conflict resolution, Algorithm explanation.

### FLT-E01 — Easy · throughput
**Ask:** Why might sending every drone along the shortest route finish later
than splitting them across two routes?
**Listen for:** Shared capacities create queues; another route provides parallel
throughput. Individual travel time is not fleet completion time. Different
routes may overlap, so splitting does not automatically double capacity.
**Probe:** Which bundled four-drone map demonstrates a four-turn spread?

### FLT-E02 — Easy · assignment
**Ask:** With three candidates, which route index is assigned to drone eight?
**Listen for:** (8-1)%3=1, the second candidate. IDs begin at one, list indices
at zero; modulo cycles through candidates. This is round-robin, not a
capacity-weighted allocation.
**Probe:** What happens if there is only one candidate?

### FLT-E03 — Easy · candidate cap
**Ask:** What does max_paths=3 limit, and what does it not limit?
**Listen for:** Returned routes including the best; alternative discovery may
still rerun once for every best-route link. max_paths1 bypasses alternatives;
nonpositive values raise. It is not a promise of exactly three discoveries.
**Probe:** Could ten exclusion searches all discover one identical alternative?

### FLT-M01 — Medium · exclusion trace
**Ask:** Explain how excluding one undirected best-route link discovers an alternative
without altering the simulator's graph.
**Listen for:** Optional frozenset parameter makes that search skip either direction;
a fresh finder runs on same graph, which remains intact. Tuple route keys deduplicate
results; costs/preferences sort alternatives before slicing.
**Probe:** Why would deleting links permanently cause later trials to be misleading?

### FLT-M02 — Medium · selection
**Ask:** Describe both trial schedules, tie handling, and a failed spread result.
**Listen for:** Shared first candidate and round-robin spread in fresh Simulators;
choose smaller line count, shared wins tie; caught ScheduleConflict in spread returns
shared. No candidates is an error. Shared failure is not hidden by that catch.
**Probe:** Why must simulations not share mutated Drone objects?

### FLT-M03 — Medium · mutation
**Ask:** Replace the spread comparison '<' with '>'. What error could exact fork
output tests catch?
**Listen for:** Chooses slower spread when spread is longer and retains slower
shared when spread is shorter; fork's spread4/shared6 would select6. Validity
can still pass while performance regresses. Equality behavior stays shared.
**Probe:** Which independent check distinguishes validity from this wrong choice?

### FLT-A01 — Advanced · enumeration limits
**Ask:** Can edge exclusion of the best route enumerate every useful alternative?
**Listen for:** No; at most one least-cost discovery per excluded edge and a
returned cap. Paths needing different exclusions or dominated single-drone
costs can be missed even if useful for capacity. Distinguish return cap from
search completeness and avoid claiming k-shortest-path enumeration.
**Probe:** Would simply increasing max_paths guarantee a missing route appears?

### FLT-A02 — Advanced · change design
**Ask:** Replace round-robin with capacity-aware allocation. What would you measure
and what must remain protected?
**Listen for:** Estimate throughput/bottlenecks/overlap, try allocations or greedy
incremental simulation, compare valid makespan. Preserve shared baseline and
independent replay; avoid overcounting shared-edge capacity as independent lanes.
Discuss extra computation and bounds.
**Probe:** How would you design an unequal-width two-route fixture?

### FLT-A03 — Advanced · failure diagnosis
**Ask:** A manually assigned pair of routes deadlocks, but the CLI still completes.
Explain how both observations can be correct.
**Listen for:** Fixed opposing routes can make progress impossible under capacity;
production planner catches failed spread and uses shared path. “Simulator can
schedule any assignment” is stronger than the actual contract. A failure may
reflect route choice, not a violated movement rule.
**Probe:** How would you expose diagnostic reasons for discarded trials without polluting stdout?
