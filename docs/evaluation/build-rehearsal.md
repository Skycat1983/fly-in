# Rehearse building the project from the beginning

Use this progression with the [learning roadmap](../learning/00-build-roadmap.md).
The lessons teach each concept; this document gives the examiner checkpoints
for checking whether the learner could reconstruct the reasoning. It describes
a sensible learning order, not a claim about the exact historical commit order.

Each stage has a small deliverable, a first question, deeper discussion, and
an exit exercise. Default to spoken design and tracing. Actual implementation
requires an explicit hands-on request and a separate practice copy. Never
erase the working application to recreate it during an ordinary voice session.

## Stage 1 — Turn prose into observable contracts

Read [requirements](../learning/01-requirements.md). Start with a one-drone
input and expected output, rather than choosing classes immediately. Separate
syntax, map relationships, movement rules, presentation, and performance.
Describe normal, restricted, blocked, and priority zones in terms of observable
behavior. Identify unrestricted start/end capacity and why waiting has no token.

**Deliverable:** A small requirement-to-example table with one legal and one
illegal case per movement rule. Include exit status and output streams for
errors. **First question:** What would a user see for an unreachable end?
**Deeper:** Which rules can be checked before simulation, and which require
replaying time? How does the PDF distinguish validity, margin and exact optimum?
**Exit exercise:** Explain one requirement, its code boundary, a positive test,
and a negative test without saying only “the tests pass.” Cards: REQ and CLI.

## Stage 2 — Choose data and ownership

Read [containers](../learning/02-containers.md) and
[objects and types](../learning/03-objects-and-types.md). Explain why a hub has
an identity, coordinates, kind, and metadata, and why a connection refers to
two identities. Compare a list of records with a name-indexed dictionary.
Introduce enums to make zone meanings explicit, and dataclasses to describe
structured values. A type annotation communicates a contract; it does not
validate arbitrary text or prevent all invalid direct construction.

**Deliverable:** Draw the MapDefinition → hubs/connections object relationships
and identify which containers may mutate. **First question:** Why use None for
unlimited capacity? **Deeper:** What does frozen protect, and why does
default_factory matter for extra dictionaries? Which object owns runtime
drone state? **Exit exercise:** Predict whether two metadata objects share an
extra dictionary and whether mutating one nested dictionary is prohibited.
Cards: PY and OOP; transfer case: MUT-01.

## Stage 3 — Parse one record, then validate a complete map

Read [parsing](../learning/04-parsing.md). Build the conceptual pipeline:
file bytes/text → numbered useful lines → record prefix/body → raw metadata →
typed records → validated map. Preserve source line numbers even while skipping
comments. Separate malformed integers from invalid relationships such as an
unknown connection endpoint. Explain why duplicate metadata must be rejected
before dictionary assignment erases the repeated occurrence.

**Deliverable:** Trace one hub line with restricted zone, color, capacity, and
an unknown custom key, naming the type at each stage. **First question:** Which
layer knows that capacity must be positive? **Deeper:** How would permitting
forward references change assembly and validation? Why is a parser generator
different from a list? **Exit exercise:** Design a minimal malformed file with
a predictable line-numbered error, then explain the endpoint-capacity exception.
Cards: SYN/PAR; mutations: MUT-01/02.

## Stage 4 — Build graph lookup without a graph library

Read [graphs](../learning/05-graphs.md). Convert validated connections into a
name-to-neighbour dictionary. Store the same Connection in both orientations
so capacity belongs to one physical link. Keep isolated hubs in the index.
Discuss lookup cost versus scanning a flat list, and the memory cost of storing
adjacency entries in both directions. Different representations trade memory,
lookup speed, and support for parallel edges.

**Deliverable:** Draw adjacency for a three-hub chain and perform a reverse
lookup. **First question:** What happens when a connection's written orientation
opposes travel? **Deeper:** How would parallel connections change the dictionary
shape and output protocol? **Exit exercise:** Explain why bidirectional topology
does not imply symmetric destination-entry costs. Cards: GR; mutation: MUT-03.

## Stage 5 — Find one route before scheduling a fleet

Read [Dijkstra](../learning/06-dijkstra.md). Begin with one drone and no
contention. Define distances, heap entries, predecessors, and settled vertices.
Explain why edge count is insufficient when restricted entry costs two. Treat
blocked as forbidden, not merely expensive. Trace reconstruction backward and
show why the result is reversed before returning it.

**Deliverable:** A hand trace of distances, queue, and predecessors for a small
normal/restricted choice. **First question:** What exactly is minimized?
**Deeper:** Which assumptions make greedy settling valid, and why would using
Euclidean coordinates as an A* estimate need a new admissibility argument?
**Exit exercise:** Explain [] for unreachable, one failure boundary in the
caller, and the difference between one-route time and fleet completion time.
Cards: DIJ; mutations: MUT-04/12.

## Stage 6 — Model one moving drone and then transit

Read [one drone](../learning/07-one-drone.md) and
[restricted transit](../learning/08-restricted-transit.md). First describe a
normal move using location and route_index. Then introduce the state that a
two-turn restricted entry requires. Separate proposing from applying so the
future fleet scheduler can reject a proposal without undoing state mutation.
A MoveProposal describes a possible transition; it is not permission to move.

**Deliverable:** WT-02's state table from memory, with your own explanation of
each transition. **First question:** Why does entry leave the index unchanged?
**Deeper:** Why should pending arrival be checked before normal route logic?
What additional state would three-turn transit require? **Exit exercise:**
Predict MUT-05 through final replay failure, not just the first incorrect index.
Cards: DRN; mutation: MUT-05.

## Stage 7 — Make moves simultaneous and enforce resources

Read [scheduling](../learning/09-scheduling.md). Add multiple drones only after
one-drone transitions are clear. Distinguish current occupancy, pending
reservations, projected commitments, and per-turn connection usage. Construct
all proposals from the same turn-start state, prune conflicting optional moves,
apply the compatible set, then print ID-sorted tokens. Explain the priority
tuple and why required arrivals cannot be postponed.

**Deliverable:** WT-01, WT-03, and WT-05 with counts, not only final output.
**First question:** Why does canceling a departure matter upstream? **Deeper:**
Does termination of selection prove eventual delivery for every assigned route?
No: an empty feasible selection can report a stuck schedule. Does a feasible
selection maximize moves? WT-05 supplies a counterexample. **Exit exercise:**
Contrast the two swap capacities and explain how to test both independently.
Cards: SCH; mutations: MUT-06/07.

## Stage 8 — Add a checker before trusting optimization

Read [testing](../learning/12-testing.md). Reconstruct state from output rather
than asking the simulator whether it followed its own rules. Check identities,
adjacency, timing, hub/link limits, and completion. Test the checker with
deliberately bad schedules, including cases in which unrelated checks would
otherwise hide a defect. A common parser is a shared assumption, not complete
independence from all production code.

**Deliverable:** One minimal invalid schedule per rule and the expected reason
for rejection. **First question:** Can every printed move be legal while the
result is incomplete? **Deeper:** How would a tiny exhaustive oracle differ
from randomized valid examples? **Exit exercise:** Construct MUT-08's capacity
two witness and explain why capacity one is less informative. Cards: VAL;
mutations: MUT-08/09.

## Stage 9 — Explore alternatives and refine the objective

Read [fleet planning](../learning/10-fleet-planning.md) and
[priority](../learning/11-priority.md). Discover alternatives by excluding
each best-route connection independently. Deduplicate routes, order candidates,
and cap the returned set. Compare a shared plan with round-robin distribution
using fresh simulation state. Only after defining shortest-time behavior,
introduce priority as a secondary lexicographic criterion.

**Deliverable:** Explain the fork improvement and WT-06. **First question:**
Why not print every trial as soon as it is simulated? **Deeper:** Does max_paths
bound internal searches or returned candidates? What if routes share a narrow
last connection? **Exit exercise:** Propose one better assignment strategy,
one cost of implementing it, and an experiment that could falsify its benefit.
Cards: FLT/PRI/PERF; mutation: MUT-10.

## Stage 10 — Expose the program and build presentation separately

Read [CLI](../learning/13-cli.md) and [rendering](../learning/14-rendering.md).
Keep default movement output a usable protocol. Translate expected input and
planning errors to clear stderr messages and nonzero statuses. Replay only
the selected schedule for visualization. Explain TTY detection, NO_COLOR,
delay validation, and cleanup on interruption. The renderer maintains display
state, but it does not choose routes or enforce all movement rules.

**Deliverable:** Narrate main from argument parsing to return status, then
trace a restricted token through the renderer. **First question:** What changes
when output is redirected? **Deeper:** Where could per-turn usage metrics be
derived accurately, especially for normal moves that never end on a link?
**Exit exercise:** Rehearse the exact LC-01 specification, select an approach,
and define a demo plus regression checks before writing code. Cards: CLI/VIS;
mutation: MUT-11. Actual timed implementation remains a separate exercise.

## Stage 11 — Measure, explain, and submit with evidence

Read [complexity](../learning/15-complexity.md),
[Python and tools](../learning/16-python-and-tools.md), and
[the final walkthrough](../learning/17-walkthrough-and-rehearsal.md).
Separate algorithm work, whole-program runtime, simulation turns, and playback
delay. State graph/drone/turn dimensions before quoting complexity. Explain
what tests, flake8, mypy, benchmark, and Git each establish; none substitutes
for all the others or for the learner's explanation.

**Deliverable:** A short evidence-backed defense using the current audit,
followed by a fresh-revision check and a demo. **First question:** What does a
successful GitHub push establish about the official submission? **Deeper:**
How would you compare an optimization fairly while keeping validity checks
independent? **Exit exercise:** Explain a known limitation candidly, identify
the next experiment, and complete the actual ten-minute drill without examiner
implementation help. Cards: DEV/PERF; official requirements: [audit](audit.md).

## Suggested session progression

For a beginner, use stages 1–3 in short teaching sessions, then 4–6, then 7–8,
then 9–11. Move on when the exit exercise is explained, not when a fixed number
of minutes has passed. For an experienced learner, sample one exit exercise
per stage and spend the remaining time on weak prerequisites. Finish with
the ordered evaluation rehearsal in [sessions.md](sessions.md), keeping
advanced extensions distinct from mandatory requirements.
