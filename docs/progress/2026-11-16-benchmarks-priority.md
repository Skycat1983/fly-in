# Benchmark baseline and priority preference — 2026-11-16

## Goal and obstacle

Record independently validated turn counts against the documented targets,
then implement priority preference. The existing replay test checked validity
without comparing completion turns. Route search treated priority hubs like
normal hubs and resolved equal costs through discovery and heap name order.

## Decision and reason

`make benchmark` runs the production parser, route finder, fleet planner, and
independent replay validator on every supplied map. It fails on invalid
schedules, input errors, or missed required-map targets. The optional challenger
must produce valid output, but exceeding its reference does not fail the run.

Route search now compares `(travel_cost, -priority_count)`. Travel time remains
the primary objective. On a tie, more priority-hub entries win. Queue entries
also include the hub name for deterministic ordering when both scores tie.
Both predecessor updates and alternative-candidate ordering use this score.
The candidate limit is applied after sorting alternatives.

For example, `(3, -2)` beats `(3, -1)`: both routes take three turns, and the
first enters two priority hubs. But `(2, 0)` beats `(3, -2)` because two turns
still beats three. Movement costs remain normal/priority = 1, restricted = 2.
Every edge increases travel time, so priority visits cannot reward a cycle
or invalidate Dijkstra's settled-node ordering. `distances` still stores only
travel time; `priority_counts` stores the secondary score separately.

This is a route preference. The fleet planner still compares its shared and
spread schedules by total completion turns; it does not optimize a separate
fleet-wide priority metric.

## Evidence

All schedules passed independent replay. Counts were unchanged by the priority
implementation:

| Map | Before | After | Target/reference |
| --- | ---: | ---: | ---: |
| Easy linear | 4 | 4 | ≤6 |
| Easy fork | 4 | 4 | ≤8 |
| Easy capacity | 4 | 4 | ≤6 |
| Medium dead end | 8 | 8 | ≤12 |
| Medium loop | 15 | 15 | ≤15 |
| Medium priority | 7 | 7 | ≤12 |
| Hard maze | 13 | 13 | ≤30 |
| Hard capacity | 16 | 16 | ≤35 |
| Hard ultimate | 26 | 26 | ≤45 |
| Optional challenger | 55 | 55 | 45 reference |

New route tests cover priority preference under swapped hub names, a shared
normal tail, multiple priority hubs, shorter normal routes, and alternative
ordering before truncation. Repeated searches also exercise score-state reset.
All 45 tests and `make lint` pass. Benchmark failure checks also confirm that
a missed required target and an invalid schedule fail, while exceeding only
the optional reference succeeds.

## Next

Add colored visual feedback, expand input and scheduling edge-case coverage,
and complete the root submission README. Further planner optimization remains
optional work guided by benchmarks; the challenger still exceeds its reference.
