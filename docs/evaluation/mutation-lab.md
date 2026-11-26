# Mutation and debugging laboratory

Use these twelve cases after the learner can explain the normal behavior.
They supplement the 144 question cards; their IDs are `MUT-01` through
`MUT-12`. They are **prediction exercises**, not instructions to change the
current project. The examiner must read the current symbol and present the
specified change without revealing the explanation.

For hands-on practice, obtain the learner's explicit request and use a separate
temporary copy or practice worktree. Apply one mutation, inspect its diff,
run a focused witness, restore the baseline, and rerun that witness. Do not
combine mutations: one defect can mask another. A tool that cannot make an
isolated copy should keep the exercise conceptual. No automatic commit or push.

Ask these questions in order, waiting between them:

1. What value or invariant first becomes wrong?
2. What is the smallest input that distinguishes the versions?
3. What will the caller actually observe: wrong output, a translated error,
   a crash, changed determinism, or no visible change on this input?
4. Which assertion would catch it, and why is that assertion independent of
   the implementation you just changed?

The explanations below are source-based predictions. They do not claim that
all twelve mutant programs have been executed. Distinguish an executed mutant
from a baseline trace, an existing related test, and a reasoned hypothesis.
The worked-trace witnesses are in [worked-traces.md](worked-traces.md).

## MUT-01 — Consuming metadata versus looking at it

**Anchor:** `parse_optional_integer` in [parse/syntax.py](../../parse/syntax.py).
Change `values.pop(key, None)` to `values.get(key)`.

**Witness:** Call the helper on `{'max_drones': '2', 'custom': 'yes'}` and
inspect both its return and the dictionary afterward. Both versions return 2.
Only the original removes `max_drones`, leaving the custom property behind.
At the record layer, recognized metadata may consequently leak into `extra`.
This is a data-contract change even if the simulator still uses the correct
typed capacity and produces the same schedule.

**Assessment:** Credit an answer that separates return value from mutation of
an aliased object. A strong test asserts the returned integer and exact remaining
keys; a weak test only asserts that parsing did not raise. Extend the discussion
to a pure helper returning both a value and a new dictionary: clearer ownership
may cost allocation and requires updating callers.

## MUT-02 — Silently accepting duplicate metadata

**Anchor:** `split_metadata` in [parse/syntax.py](../../parse/syntax.py).
Remove the `if key in metadata` rejection, retaining assignment.

**Witness:** `hub: middle 1 0 [color=red color=blue]`. The dictionary silently
keeps blue; the original reports a duplicate key with its source line.
Neither graph construction nor routing can recover the lost occurrence from
the resulting dictionary. This is why some validation must happen before
normalization discards evidence.

**Assessment:** Ask for a parser assertion on InputFormatError, line context,
and cause. A CLI-level check should additionally require status 1, stderr
beginning with Error, and no movement output. Do not insist on every character
of an incidental diagnostic unless exact wording is part of the contract.

## MUT-03 — Accidentally making the graph directed

**Anchor:** `Graph.__init__` in [graph.py](../../graph.py).
Remove only the second adjacency assignment, from stored destination to source.

**Witness:** Define a single connection as `connection: end-start` and ask for
a route from start to end. The original exposes it in both directions; the
mutant has no outgoing neighbour at start. The route finder returns an empty
route; the CLI's planning boundary reports an error instead of a movement line.
A map whose edges all happen to be written in travel direction can still pass.

**Assessment:** Require both an adjacency assertion and an end-to-end witness.
Advanced discussion: destination-entry weights are direction-dependent even
though the connection itself is bidirectional. That is not a contradiction.

## MUT-04 — Reconstructing a route backward

**Anchor:** `RouteFinder.find_shortest_path` in
[route_finder.py](../../route_finder.py). Remove `route.reverse()`.

**Witness:** A single-drone start→middle→end chain. Predecessor reconstruction
returns end,middle,start. The route-search unit test should catch incorrect
ordering directly. Public simulation rejects the wrong endpoints before
moving any drone; main catches that ValueError and reports failure.

**Assessment:** Distinguish the first wrong return value from the later user
symptom. Do not predict a silently reversed successful flight: the simulator's
route-boundary validation is a second defense. Discuss why a focused routing
test remains useful even when integration tests catch the downstream error.

## MUT-05 — Incrementing the index before restricted arrival

**Anchor:** The restricted-entry MoveProposal in `Drone.propose_move`,
[simulator.py](../../simulator.py). Use `next_index` instead of
`self.route_index` for that proposal's next_route_index; leave required arrival
logic unchanged.

**Witness:** WT-02. Entry changes index to 1; the next required arrival changes
it again to 2 while location is still restricted. On the following turn the
drone appears to be at the last route index and proposes nothing. Traversal
returns only the entry and arrival lines. Independent replay rejects missing
delivery to goal.

**Assessment:** Require a table showing the inconsistency between location and
index. “It goes too fast” is insufficient. Discuss whether deriving completion
from location would detect this defect and why keeping multiple representations
consistent is still necessary for valid next-step lookup.

## MUT-06 — Counting a required arrival twice

**Anchor:** `Simulator._choose_moves`, [simulator.py](../../simulator.py).
Replace the `if not move.required` guarded addition with an unconditional
`occupancy[target.name] += 1`.

**Witness:** WT-02, capacity one. At the start of arrival turn the pending
destination already contributes one reservation. Adding another reports two.
The required proposal cannot be discarded, so selection raises
“Required arrivals exceed available capacity.” The valid single-drone route
fails despite no contention.

**Assessment:** Ask why clearing pending during apply_move does not help:
selection must succeed before application occurs. Require a restricted
one-drone regression rather than relying only on a crowded benchmark whose
failure would obscure the causal step.

## MUT-07 — Keeping stale projections after rejecting a move

**Anchor:** The recomputation loop in `Simulator._choose_moves`.
Imagine a refactor that removes a conflicting move but returns the remaining
set without rebuilding hub occupancy. This is a behavioral mutation, not a
claim that deleting a single line implements that refactor correctly.

**Witness:** WT-05. Rejecting D4 while retaining D1,D2,D3 leaves D4 physically
at c and sends D2 into the same capacity-one hub. The earlier departure from c
was canceled; the original projection no longer describes the accepted set.

**Assessment:** Request the new counts, not just “race condition.” This code is
single-threaded; the problem is modeling simultaneous dependencies, not a
Python thread interleaving. Compare the locally chosen D3-only set with the
alternative valid D1,D2,D4 set to separate safety from throughput optimality.

## MUT-08 — Printing a drone twice in one turn

**Anchor:** The `drone_id in seen` rejection in `ScheduleValidator.validate`,
[schedule_validator.py](../../schedule_validator.py). Remove only that rejection.

**Witness:** A one-drone start→middle→end map with start–middle link capacity
two; validate `['D1-middle D1-middle', 'D1-end']`. The repeated moves use the
same turn-start source and overwrite one next_positions entry. Link use two
fits, final hub use one fits, so other checks need not expose duplication.
The original rejects the first line. With capacity one, the link check would
mask the missing duplicate-ID check.

**Assessment:** This is a test-design exercise about isolating one invariant.
Ask why the witness deliberately raises link capacity, and why running only
valid simulator output is insufficient for testing a validator.

## MUT-09 — Accepting an incomplete schedule

**Anchor:** Final all-delivered check in `ScheduleValidator.validate`.
Remove the final `if any(...)` block, keeping per-turn checks.

**Witness:** Pass an empty list for a valid one-drone map with distinct start
and end. No turn loop runs. The original raises “Not every drone reached the
end hub”; the mutant returns normally. A prefix of an otherwise valid schedule
is another useful witness.

**Assessment:** Explain local safety versus end-state completion: every emitted
move may obey all rules while the task remains unfinished. Extend to a partial
streaming validator with an explicit finalize operation; checking a prefix and
certifying a finished result are different API contracts.

## MUT-10 — Choosing the slower fleet trial

**Anchor:** Final comparison in `FleetPlanner.choose_schedule`,
[fleet_planner.py](../../fleet_planner.py). Replace `<` with `>`.

**Witness:** Use the supplied simple fork and inspect both trial lengths. When
spread is faster, the mutant selects shared; when spread is slower, it selects
spread. Both can remain valid, so ScheduleValidator alone cannot catch this
regression. On equal lengths the shared result is still retained.

**Assessment:** Ask for an assertion on the chosen completion time in addition
to replay validity. Discuss why the fastest of these two trials is still not
necessarily the globally best assignment. Refer to candidate discovery and
round-robin limitations rather than asserting a stronger optimization claim.

## MUT-11 — Diagnostics corrupting the default output protocol

**Anchor:** The ordinary output branch in [main.py](../../main.py).
Insert a stdout line such as `Selected 4 turns` before printing movements.

**Witness:** Capture default CLI stdout on the linear map and pass its lines
to ScheduleValidator. The new words are not movement tokens. Exit status zero
does not make the output acceptable. Visual mode deliberately has a different
display contract; its frames should not be passed as movement lines.

**Assessment:** Require a design preserving the existing default protocol:
an explicit diagnostics option and an appropriate separate channel, or the
visual UI, depending on the feature. For LC-01, tests should cover both the
new requested usage view and unchanged default movement output.

## MUT-12 — A removed guard is not automatically a witnessed bug

**Anchor:** The visited guard in `RouteFinder.find_shortest_path`.
Discuss processing every popped heap entry while retaining strict score
improvement. Do not merely remove the `if` line and leave invalid indentation.

**Witness:** Start with a linear graph and WT-06. Predict whether the returned
route changes before claiming a defect. Generic Dijkstra discussions often
use repeated improvements to one vertex; in this graph, all incoming moves to
the same destination have the same destination-derived entry score. A generic
edge-weighted counterexample is not automatically constructible here.

**Assessment:** Credit “these cases do not distinguish the versions” with a
reason. Ask what the guard communicates about settled state, how generalized
edge weights alter the reasoning, and what instrumentation would measure
additional expansions. Do not reward unsupported claims that positive-weight
cycles necessarily cause an infinite loop: strict score improvement matters.

## Debrief a debugging attempt

Record the hypothesis, smallest witness, prediction, observed outcome, and
revised explanation. If a prediction was wrong, ask which hidden assumption
failed. If a test passes under a mutation, ask whether the mutation is harmless
under the current model, the witness is weak, or another check masked it.
Only call a mutant “killed” when an executed check distinguished it. Pair this
with the [answer rubric](answer-rubric.md), not a count of memorized bug names.
