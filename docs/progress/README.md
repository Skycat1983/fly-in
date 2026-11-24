# Progress board

Updated 2026-11-24. See the [restart checkpoint](2026-10-29-restart.md),
[normal-movement checkpoint](2026-11-04-normal-movement.md), and
[restricted-transit checkpoint](2026-11-04-restricted-transit.md). The recent
milestones are [shared-route scheduling](2026-11-04-shared-route.md) and
[manual fork assignment](2026-11-04-manual-fork.md). These were followed by
[schedule replay validation](2026-11-04-schedule-replay.md), following
[candidate discovery](2026-11-04-candidate-routes.md) and
[automatic assignment](2026-11-04-automatic-assignment.md).
The [benchmark baseline and priority preference](2026-11-16-benchmarks-priority.md)
checkpoint is followed by the latest milestone:
[terminal visualization](2026-11-16-terminal-visualization.md).

## Current goal

Complete submission documentation and edge-case coverage.
All nine required maps meet their documented turn targets;
`make benchmark` repeats this check with independent schedule validation.
The [talking points](../talking-points.md) cover the implemented changes and
demo commands. All 53 tests, lint, and required-map benchmarks pass as of
2026-11-24.

## Milestones

- [x] Parse and validate maps into typed records.
- [x] Index hubs and connections in `Graph`.
- [x] Find one least-cost route with Dijkstra; return `[]` if unreachable.
- [x] Simulate one drone through normal zones, including CLI movement lines.
- [x] Handle one drone entering a restricted zone over two turns.
- [x] Move multiple drones along one route.
- [x] Enforce hub and connection capacities with simultaneous moves.
- [x] Wait on capacity conflicts and report a turn with no possible move.
- [x] Schedule manually assigned routes on the simple fork in four turns.
- [x] Discover alternative route candidates on the simple fork.
- [x] Assign drones to candidate routes automatically with a two-plan trial.
- [x] Independently replay and validate schedules on all supplied maps.
- [x] Prefer priority zones among suitable equal-cost routes.
- [x] Add colored visual feedback.
- [x] Compare turn counts with the supplied map targets.
- [ ] Complete submission README, parser edge cases, docstrings, and lint.

## Open decisions

- Check whether excluding one best-route connection finds enough candidates
  on harder maps; it does not enumerate all alternatives.
- Decide how to improve assignment beyond a shared plan and one round-robin
  spread, especially where routes share bottlenecks.
- Decide whether a future multi-route scheduler needs a more general move
  selector than the current one-route, furthest-first order.

## Logging rule

When a milestone is done or a tricky issue is resolved, add one short dated
file here: **goal → obstacle → decision and reason → evidence → next**. Update
this board at the same time. Combine routine sessions into one milestone log.
