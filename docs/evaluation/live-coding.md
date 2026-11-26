# Live coding drills and interviewer answer guides

The first drill follows the supplied sheet. Others extend learning beyond the
assessment. Read prompts aloud; keep solution guidance silent until after an
attempt, or reveal it progressively in tutor mode. The production code is not
modified by this document.

## LC-01 Exact evaluation task

**Prompt:** In no more than ten minutes, add a way to display, for each turn,
the capacity usage of one zone and one connection. For example, “Zone X: Y/Z
drones; connection A-B: Y/Z capacity used.” Use an entry point that fits this
architecture, then demonstrate it with a test case.

A CLI flag, visual-frame annotation, or separate diagnostic stream are valid
approaches. Do not require a full new UI or preselect the learner's design.
Normal movement output should remain usable. Ask the learner to clarify the
meaning and timing of each count before implementation.

### Clarifications the learner should establish

- Which hub and link are selected? A small fixed demonstration selection can
  meet the narrow task if clearly stated; configurable selection is useful
  but should not consume the whole time budget.
- Zone usage should mean actual occupants after the turn. If showing reserved
  arrivals too, label them separately rather than calling them physical occupants.
- Link usage means drones whose accepted movement used that link during the
  turn, including normal moves, restricted entry, and restricted arrival.
- Both directions share one connection capacity. Use canonical link identity.
- Start/end capacity is unlimited; format it as “unlimited,” not “None” or a
  fabricated numeric maximum. Decide whether turn zero displays zero link use.

### Expected reasoning and likely code locations

Map values are already parsed: Hub.metadata.max_drones and
Connection.metadata.max_link_capacity. The parser normally needs no change.
The graph can resolve links by either endpoint order.

Two reasonable approaches:

1. Derive metrics while replaying the **chosen** output: preserve previous
   positions, interpret each movement's link, count usage, update final positions,
   then display physical hub occupancy. TerminalRenderer is a natural view,
   but normal-hop and arrival link usage need explicit reconstruction.
2. Record metrics from accepted MoveProposal objects inside simulation, then
   return/store them with each trial's result and present only the chosen trial.
   This uses direct link references but changes planner/result interfaces more.

An independent replay metrics helper is another coherent boundary. Require a
justified choice, not an exact match to an answer-key architecture. Never print
both planner trials as if they were one schedule.

### The subtle connection-counting mistake

Counting only drones whose **final location** is a Connection misses normal
one-turn movements and restricted arrivals. For replay, determine the used
link from the turn-start state and token:

- Target is a connection label: entry uses that named link.
- Previous state is a connection and target is its pending hub: arrival uses
  the previously occupied link.
- Previous and target states are hubs: use their adjacency link.

Then count one use per accepted movement, regardless of direction. At the end
of the turn, count Hub locations for actual occupancy. The simulator's combined
occupancy-plus-reservation projection is not a physical occupancy display.

### Demonstration with expected counts

Use the supplied two-drone linear map. Select waypoint1 and start-waypoint1:

| Turn | waypoint1 occupants / capacity | start-waypoint1 uses / capacity |
| --- | --- | --- |
| 0 if shown | 0/1 | 0/1 |
| 1 | 1/1 | 1/1 |
| 2 | 1/1 | 1/1 |
| 3 | 0/1 | 0/1 |
| 4 | 0/1 | 0/1 |

At turn two, D1 leaves waypoint1 while D2 enters. Counting tokens mentioning
waypoint1 is not a general substitute for maintaining final positions.

For a single drone on examples/one_drone_restricted.txt, select restricted and
start-restricted:

| Turn | restricted occupants / capacity | start-restricted uses / capacity |
| --- | --- | --- |
| 1 | 0/1 | 1/1 |
| 2 | 1/1 | 1/1 |
| 3 | 0/1 | 0/1 |

This catches the tempting error of reporting zero link use on the arrival turn.
A reversed stored link label and an opposing-direction fixture are good follow-ups.

### Ten-minute practice budget

| Time | Activity |
| --- | --- |
| 0–1 min | Clarify selection, output mode, count semantics |
| 1–3 min | Locate parsed capacities and appropriate accepted-move/replay state |
| 3–7 min | Implement smallest coherent display |
| 7–9 min | Run linear and restricted demonstrations; inspect counts |
| 9–10 min | Explain the diff, verify default output, state limitations |

These are suggested pacing checkpoints, not proof that someone completed them.
The examiner must use actual elapsed time or explicitly call it approximate.

### Acceptance criteria and assessment

A working attempt shows both resources every relevant turn, uses capacities
from the map, counts actual usage correctly, and demonstrates the change in
execution. It preserves the original simulation behavior and clearly separates
optional diagnostics from the default movement protocol. Unknown selections
should fail clearly if selection is configurable.

A partial implementation, an AI-written solution, or a voice-only design does
not establish successful learner live coding. Record what the learner actually
implemented and demonstrated. Discuss missing coverage after timing ends.

## LC-02 Easy Display and input changes

**Prompt:** Add a named color alias and demonstrate both interactive color and
NO_COLOR behavior. **Expected scope:** COLORS or named-color policy, renderer
test, docs if user-facing. **Probe:** Why should color not influence route cost?

**Prompt:** Reject a new malformed metadata example with its source line.
**Expected scope:** identify whether existing syntax already rejects it, then
add a meaningful regression before any parser change. **Probe:** Why avoid
changing valid input semantics merely to make a new test pass?

## LC-03 Medium Query and diagnostics changes

**Prompt:** Add an opt-in report explaining why shared or spread won.
**Expected scope:** FleetPlanner comparison/result diagnostics and CLI/view;
keep chosen movement lines unchanged. **Acceptance:** show trial turns, tie
policy, and failed-spread fallback without reporting discarded trial moves as
actual output. **Probe:** Is catching every exception a good trial-failure policy?

**Prompt:** Add a configurable candidate cap. **Expected scope:** argparse integer
validation, RouteFinder parameter, docs/tests. **Acceptance:** cap includes best;
zero rejected; no promise that discovery does only K searches. **Probe:** How
would you measure whether a larger cap improves this map?

## LC-04 Medium Testing changes

**Prompt:** Write a test proving the validator rejects duplicate drone moves in
one turn, with capacities high enough that overflow is not the first failure.
**Expected scope:** small fixture and specific expected error. **Probe:** How
would a weaker fixture let the wrong guard satisfy your assertion?

**Prompt:** Add a test showing a stopped partial schedule is invalid even though
every emitted turn is legal. **Acceptance:** failure is incomplete delivery,
not bad syntax or adjacency. **Probe:** Why is final-state validation separate?

## LC-05 Advanced Design before coding

**Prompt:** Generalize restricted movement to configurable durations. First
produce a design and regression plan; do not promise a ten-minute production
implementation. **Expected scope:** state duration, resource reservations,
output/replay semantics, route costs, renderer and tests.

**Prompt:** Stream the chosen schedule without retaining all movement strings.
**Expected scope:** trial scoring versus final replay/regeneration, deterministic
state, errors before/after output, API changes, memory measurements. **Probe:**
How can you choose the better of two plans before committing output to stdout?

These advanced tasks are educational extensions, not additional requirements
invented for the evaluation.
