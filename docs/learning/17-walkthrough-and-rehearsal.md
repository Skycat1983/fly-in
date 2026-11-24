# Walk through a complete run and rehearse the explanation

Prerequisite: all earlier lessons. This is the final connection between the
individual concepts. Use the short answers to check understanding, then give
the explanation in your own words without reading them.

## Trace the fork from input to delivery

Start with:

```sh
python3 main.py maps/easy/02_simple_fork.txt
```

**Input:** four drones, a junction with capacity two, two branch hubs of capacity
one, and an unlimited goal. The start-to-junction link has capacity two.

**Parsing:** the parser creates typed Hub and Connection values, checks unique
names and valid links, and returns a MapDefinition. Source line numbers have
served their validation purpose; the simulation works with the typed map.

**Graph:** each link is indexed in both directions. Looking up junction's
neighbors does not require rescanning the original file.

**Route search:** both branches cost three movement turns for one drone.
The normal-zone tie is resolved deterministically. Excluding a link on the
best branch discovers the other route. Shared links may produce no alternative
when their removal disconnects start from goal.

**Fleet planning:** the shared-route trial takes six turns. The spread trial
assigns D1/D3 to path A and D2/D4 to path B. That trial takes four turns, so
its output is selected.

**Turn scheduling:** at turn one, two drones can use the wide incoming link
and occupy the junction. At turn two, those drones leave along separate
branches while the remaining drones enter junction in the same turn.

| End of turn | D1 | D2 | D3 | D4 |
| --- | --- | --- | --- | --- |
| 0 | start | start | start | start |
| 1 | junction | junction | start | start |
| 2 | path_a | path_b | junction | junction |
| 3 | goal | goal | path_a | path_b |
| 4 | goal | goal | goal | goal |

**Output:** movements only, sorted by drone ID per turn. Waiting drones are
omitted and delivered drones stop generating new movement tokens.

**Validation:** a separate replay checks the public schedule against the map.

**Visualization:** the same movement lines can be replayed as hub-list frames,
with no new route choice or capacity decisions.

## A short presentation sequence

1. Explain the objective and distinguish a route from a schedule.
2. Show the input, especially a zone type and a capacity override.
3. Trace parser → graph → route finder → fleet planner → simulator.
4. Explain one normal move, then the two restricted transitions.
5. Demonstrate simultaneous departures freeing space, including the swap case.
6. Explain the priority tuple and why time remains the primary objective.
7. Show independent replay and benchmark results.
8. Demonstrate the renderer and state the current optimization limitations.

Do not start with every helper function. Start with the problem the helper
solves, then show its implementation if asked.

## Questions to answer without the code open

**Why use Dijkstra instead of BFS?** Movement weights differ because restricted
entry takes two turns. BFS minimizes edge count when weights are uniform;
Dijkstra handles the positive movement weights used here.

**Why can a negative priority count be in the queue?** It is a secondary
lexicographic preference. Each traversal still increases the primary travel
cost. It is not a negative movement-time edge.

**Why use frozenset for a link but tuple for a route?** Link endpoint order does
not matter; route order does. Both representations can be dictionary keys when
their members are hashable.

**Why do you need both location and route_index?** Location records the physical
hub or connection. Index records the last reached hub in the assigned plan.
During transit, location changes while index remains at the source.

**How do you prevent a restricted drone waiting in transit?** Reserve its
future destination slot when accepting entry, then protect its arrival proposal
on the next turn.

**Why check all movements together?** A legal arrival may depend on a simultaneous
departure. A sequential check against old occupancy can wrongly reject it.

**Why recompute after rejecting one proposal?** A rejected departure no longer
frees its source capacity. Other arrivals may then need to be rejected too.

**Is your schedule always optimal?** No. Candidate discovery, round-robin
assignment, and deterministic pruning are bounded heuristics. All required
supplied targets pass, but a better allocation may exist.

**How do you know the output is valid?** Independent replay checks adjacency,
zone rules, capacities, restricted timing, and final delivery. Focused negative
tests verify that the checker rejects known violations.

**Why does the renderer keep position state if the simulator already has it?**
It consumes completed output rather than live Drone objects. Its replay state
lets it display waiting drones whose IDs are absent from a turn's tokens.

**What would you optimize next?** Measure whether candidate discovery,
assignment, conflict selection, or output memory is the bottleneck. Change one
policy and compare validated results, retaining the simpler cases as regressions.

## Practice small changes

Do these in a practice branch. Predict the affected components before editing.

| Exercise | Likely scope | What to verify |
| --- | --- | --- |
| Add a named color alias | Renderer color mapping | Interactive color and plain fallback behavior |
| Change default playback delay | CLI default and documentation | Explicit delay still overrides it |
| Return up to four candidates | Route finder caller or default | Cap includes best; discovery remains bounded by best-route exclusions |
| Make equal-time fleet ties prefer spread | Fleet planner comparison | Valid output, unchanged shorter-plan choice |
| Add an invalid metadata example | Parser tests | Correct source line and cause, no partial schedule |
| Show waiting drone count | Renderer frame formatting | Delivered drones are not counted as waiting |

Changing restricted movement from two turns to three is a larger exercise:
it would affect state, output semantics, mandatory-arrival timing, reservations,
validator rules, tests, and documentation. Recognizing that scope is part of
understanding the architecture; do not treat it as changing one numeric cost.

## Commands for a complete rehearsal

```sh
python3 main.py maps/easy/02_simple_fork.txt
python3 main.py examples/one_drone_restricted.txt
make visualize MAP=maps/easy/02_simple_fork.txt
python3 main.py examples/one_drone_restricted.txt --visualize --delay 0.8
make test
make lint-strict
make benchmark
```

The current required-map turn counts are easy 4/4/4, medium 8/15/7, and hard
13/16/26. The optional challenger takes 55 against a reference of 45. The
67-test suite includes additional subcases. Report these as observed evidence,
not a guarantee for every possible map.

## Final self-assessment

You are ready to explain a component when you can name its inputs, outputs,
owned state, invariants, failure cases, and reason for existing. You should
also be able to show a small example where removing it causes a specific bug.

Ask a peer to choose a drone and pause a trace at an unexpected turn. Explain
its location, route index, pending destination, and next proposal. Then ask
them to change a capacity and predict the effect before running the program.
A prediction you can justify is stronger evidence of understanding than a
memorized description of every method.

Return to the [learning index](README.md) for any concept that remains unclear,
or use the [short talking points](../talking-points.md) for presentation notes.
