# Progress board

Updated 2026-11-26. See the [restart checkpoint](2026-10-29-restart.md),
[normal-movement checkpoint](2026-11-04-normal-movement.md), and
[restricted-transit checkpoint](2026-11-04-restricted-transit.md). The recent
milestones are [shared-route scheduling](2026-11-04-shared-route.md) and
[manual fork assignment](2026-11-04-manual-fork.md). These were followed by
[schedule replay validation](2026-11-04-schedule-replay.md), following
[candidate discovery](2026-11-04-candidate-routes.md) and
[automatic assignment](2026-11-04-automatic-assignment.md).
The [benchmark baseline and priority preference](2026-11-16-benchmarks-priority.md)
checkpoint was followed by
[terminal visualization](2026-11-16-terminal-visualization.md). The latest
implementation checkpoint is the [submission review](2026-11-24-submission-review.md).
The latest assessment is the [2026-11-26 evaluation audit](../evaluation/audit.md).
The [practice-pack checkpoint](2026-11-26-evaluation-practice.md) records its
documentation scope, final verification, and remaining learner tasks.

## Current goal

Use the [evaluation audit](../evaluation/audit.md) and
[voice examiner pack](../evaluation/README.md) to prepare the defense. Core
checks pass; circular loop misses the new sheet margin, two required maps miss
exact optimum, and challenger misses 43. Speed is non-failing in the sheet.
Official submission scope, learner explanation, and live coding need review.

Prepare for peer review using the [learning guide](../learning/README.md).
The root README is complete, with helaouta as author. The existing package,
test, and documentation structure is retained, including a dedicated learning
directory.
All nine required maps meet their older subject turn targets;
`make benchmark` repeats this check with independent schedule validation.
The [talking points](../talking-points.md) cover the implemented changes and
demo commands. All 67 tests, mandatory/strict lint, and required-map benchmarks
pass; the evaluation audit rechecked these on 2026-11-26.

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
- [x] Expand parser, CLI, and scheduling edge cases; review docstrings and lint.
- [x] Complete the root README and retain the existing repository structure.
- [x] Add a progressive learning guide with separate concept lessons.
- [x] Audit the supplied evaluation sheet and add 144 tiered voice-practice cards.
- [x] Expand practice with eleven build stages, six worked traces, twelve mutation cases, and an answer rubric.
- [ ] Complete learner rehearsal, timed live coding, and submission-scope review.

## Open decisions

- Check whether excluding one best-route connection finds enough candidates
  on harder maps; it does not enumerate all alternatives.
- Decide how to improve assignment beyond a shared plan and one round-robin
  spread, especially where routes share bottlenecks.
- Evaluate further scheduling improvements beyond deterministic simultaneous
  projection and conflict pruning, guided by measured turn counts.

## Logging rule

When a milestone is done or a tricky issue is resolved, add one short dated
file here: **goal → obstacle → decision and reason → evidence → next**. Update
this board at the same time. Combine routine sessions into one milestone log.
