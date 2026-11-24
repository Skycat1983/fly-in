# Build the project in working stages

Prerequisite: none. Read this before the concept lessons.

A useful construction order makes each new problem small enough to reason
about. Do not start by trying to schedule fifteen drones on a hard map. First
make one input, one route, and one drone work correctly.

## The stages

| Stage | Build | Evidence before moving on | Lessons |
| --- | --- | --- | --- |
| 1 | A written model of hubs, links, drones, and turns | Explain one normal move and one restricted move on paper | 01 |
| 2 | Typed map values | Construct a hub and connection without reading a file | 02–03 |
| 3 | A parser | Parse a tiny map; reject an unknown endpoint with a useful error | 04 |
| 4 | Graph lookup | Get a connection from either endpoint order | 05 |
| 5 | One least-cost route | Find a linear route and return `[]` when unreachable | 06 |
| 6 | One normal-moving drone | Emit each destination once and stop after delivery | 07 |
| 7 | Restricted movement | Emit connection, then destination, on consecutive turns | 08 |
| 8 | Multiple drones on one route | Respect capacities while allowing same-turn departures | 09 |
| 9 | Two manually assigned routes | Use both fork branches and validate the schedule | 09–10 |
| 10 | Automatic candidate discovery and assignment | Compare shared-route and spread completion times | 10 |
| 11 | Priority preference | Win an equal-cost tie without choosing a slower route | 11 |
| 12 | Independent replay and benchmarks | Reject deliberately invalid schedules; record valid turn counts | 12 |
| 13 | CLI and visual replay | Keep plain output exact and replay it without changing scheduling | 13–14 |
| 14 | Review and explain | Pass checks, understand complexity, demonstrate a small modification | 15–17 |

Tests should begin at stage 2, not wait until stage 12. Stage 12 adds a second
implementation of the movement checks and a repeatable performance comparison.
This sequence is a teaching plan; the repository's historical implementation
order differs in some details.

## Keep each stage runnable

At stage 5, the program may return a route such as:

```python
["start", "middle", "goal"]
```

At stage 6, the same plan becomes a schedule:

```text
D1-middle
D1-goal
```

At stage 8, two drones with capacity-one links produce:

```text
D1-middle
D1-goal D2-middle
D2-goal
```

Each stage adds behavior while retaining the simpler case. When a later change
breaks the one-drone case, a small regression test tells you immediately.

## Decide the boundaries before filling in methods

The parser answers “What does this file describe?” Graph lookup answers “What
is connected?” Route search answers “Where could a drone go?” Scheduling answers
“Which proposed moves fit this turn?” Rendering answers “How can a person see
those movements?”

If the renderer needs to decide who waits, its responsibility has expanded into
scheduling. If route search reads raw metadata text, parsing has leaked into
routing. Boundaries reduce the amount of code you must understand at once.

## A practical learning session

Pick one stage. Write its input and expected output before implementation.
Trace it by hand. Read or build the smallest relevant method. Run a focused
test, then the existing suite. Finally, explain what changed without looking
at the code. Stop and revisit any line you can only describe as “Python does
something here.”

## Say it aloud

- “I build a correct vertical slice first: a tiny map, one path, and one drone.”
- “I introduce restricted transit before competition, so I can separate timing
  mistakes from capacity mistakes.”
- “I manually assign routes before automating assignment. That distinguishes
  a scheduling bug from a route-selection bug.”

## Try it

You get correct routes but incorrect printed turn counts. Which component do
you inspect first? Why would immediately changing Dijkstra be a poor experiment?

**Check your answer:** inspect scheduling and its output recording. A correct
route does not specify waiting or simultaneous moves. Changing route search
would alter a separate variable before establishing where the timing is wrong.

Next: [requirements and invariants](01-requirements.md).
