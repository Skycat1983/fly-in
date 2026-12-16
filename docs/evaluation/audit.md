# Audit against the supplied Fly-in evaluation sheet

> Historical snapshot. For the current PDF v3.1 results see the
> [benchmark table](../../README.md#verification) and [reproduction steps](reproduce.md).

Reviewed 2026-11-26 against [fly-in-evaluation.md](../../fly-in-evaluation.md).
Code baseline: `787f9e06acc330e862fa9f4d587878880a8b9189`. The user-supplied
sheet is included alongside this documentation for remote access. This audit
changes documentation, not the routing or scheduling implementation.

**Conclusion:** the tested core functional requirements are supported by the
current checks. This is not an unconditional pass of the full evaluation.
Performance checkboxes differ from the old benchmark targets, and repository
scope, OOP interpretation, learner explanation, and live coding remain review
items. No observed test demonstrates a core functional failure.

## Evidence and its limits

- All 67 existing tests pass, including parameterized invalid inputs, CLI
  errors, simultaneous moves, opposing traffic, transit, and visualization.
- Literal `python3 -m flake8 .` and `python3 -m mypy .` pass. `make lint` and
  `make lint-strict` also pass; mypy checks 28 source files.
- All ten bundled schedules pass independent replay, including the nine
  required easy/medium/hard maps. Their measured times are below.
- Additional probes verified omitted metadata defaults, comments/blank lines,
  CLI rejection of zero/negative/noninteger regular-hub and link capacities,
  and 200 drones with capacity 1,000,000 completing in two valid turns.
- A temporary local Git clone into an empty directory passed the 67 tests.
  `make run`, `make debug` (enter pdb, then quit), and `make clean` were exercised
  there. `install` was inspected as a pip requirements installation, not tested
  through a fresh network dependency installation in this audit.
- Imports were checked for networkx and graphlib; manual review found custom
  graph/search code using standard-library containers and heapq, not another
  graph library. Terminal behavior is exercised by tests; visual usefulness
  should also be demonstrated in the actual evaluation terminal.

This establishes behavior on these cases and this interpreter/environment.
It does not prove behavior on all possible maps, a fresh Python installation,
or the current contents of the official submission repository. The attached
map archive and new subject URL in the sheet were not fetched or compared;
map claims below concern the bundled files named in this repository.

## Requirement matrix

Statuses: **verified** means a concrete local check supports the claim;
**supported** includes code inspection with a stated limit; **review** requires
human or external confirmation; **not met** is an observed unmet criterion.

| Sheet section | Status | Evidence and qualification |
| --- | --- | --- |
| Learner present and able to defend | Review | Cannot be established by automated checks or prepared notes |
| Work submission and requested files only | Review | Sheet names a Vogsphere repository; configured origin is GitHub. No verification of the Vogsphere head. Tracked learning/docs/tests may need an agreed submission scope |
| README | Verified content | Author opening line, Description, Instructions, Resources/AI disclosure, algorithm, visualization, input/output example present. Heading aligned to “Algorithm explanation” during documentation work |
| OOP | Supported; review interpretation | Core components are classes with separated responsibilities; syntax, formatting, validation helpers and entry points include module-level functions. Composition is used; inheritance exists for domain errors and enums. A literal prohibition on all helper functions is not established by tests |
| Type safety and style stop conditions | Verified | Direct flake8/mypy, mandatory flags, and strict mode pass |
| Custom graph implementation | Verified inspection | Graph indexes links in both directions; RouteFinder implements search; no forbidden graph imports found |
| Makefile | Supported | All five required rules exist. run/debug/clean executed in temporary clone; lint executed; install recipe inspected only |
| Valid input and defaults | Verified cases | Parser tests plus default-value probe: normal zone, color None, regular capacity one, link capacity one; start/end unlimited |
| Parser errors | Verified listed categories | Missing/duplicate endpoints and counts, malformed syntax, invalid zone, capacities, duplicate names/links, undefined/forward endpoints. CLI exits 1 with Error on stderr and no simulation output for tested bad files |
| Zone occupancy | Verified cases | Shared route, bottleneck, merging, capacity-two, unrestricted endpoints; all map output replayed |
| Movement costs | Verified cases | Normal/priority one; restricted entry then mandatory arrival; blocked skipped/rejected; priority tie tests independent of hub names |
| Connection capacity | Verified cases | Shared and opposite-direction link use; capacity-one/two tests and capacity-1,000,000 probe |
| Visualization | Supported by tests; demo required | --visualize shows zones, positions, waits, transit, delivery. Known colors use ANSI; arbitrary names have approximations. TTY/NO_COLOR/TERM affect actual display |
| Simple scenarios and output | Verified | Single linear drone, four-turn fork, all bundled maps, exact movement output, omitted waiting drones |
| Correct termination | Verified cases | No extra movement after delivery; validator rejects output continuing after completion |
| Valid paths | Verified cases | Linear, forks, blocked/unreachable, weighted routes, bottlenecks and supplied maps |
| Conflict resolution | Verified cases | Simultaneous projection, conflict pruning, protected arrivals; impossible spread falls back to a shared route |
| Learner algorithm explanation | Review | Learning guide/question bank are preparation, not evidence of unaided understanding |
| Nine required maps solved correctly | Verified | Independent replay of every required map; every drone delivered |
| All nine within +25% margin | Not met | Circular loop 15 > 13; eight other maps fit |
| All nine exact optimum | Not met | Circular loop 15 vs 10; priority puzzle 7 vs 6; seven others match |
| Edge cases | Verified requested examples | Single drone, bottlenecks, disconnected error/no hang, very high hub and connection capacities |
| Code quality | Supported; reviewer judgment | Typed structured components, docstrings, readable tests; passing lint is not a complete quality assessment |
| Ten-minute live coding | Not assessed | Per-turn zone/link usage display is not implemented as a feature. Learner must make and demonstrate the change live; see the dedicated drill |
| Challenger optimum 43 | Not met | Current valid result is 55 turns |

Parser capacity exceptions remain as specified by the subject: start/end
`max_drones` metadata is ignored, including invalid-looking values. Do not
misclassify that documented exception as a missed regular-zone validation.

## Performance using this sheet

| Map | Actual | Sheet optimum | +25% ceiling | Within margin | Exact |
| --- | ---: | ---: | ---: | --- | --- |
| easy/01_linear_path | 4 | 4 | 5 | Yes | Yes |
| easy/02_simple_fork | 4 | 4 | 5 | Yes | Yes |
| easy/03_basic_capacity | 4 | 4 | 5 | Yes | Yes |
| medium/01_dead_end_trap | 8 | 8 | 10 | Yes | Yes |
| medium/02_circular_loop | 15 | 10 | 13 | No | No |
| medium/03_priority_puzzle | 7 | 6 | 8 | Yes | No |
| hard/01_maze_nightmare | 13 | 13 | 17 | Yes | Yes |
| hard/02_capacity_hell | 16 | 16 | 20 | Yes | Yes |
| hard/03_ultimate_challenge | 26 | 26 | 33 | Yes | Yes |
| Optional challenger | 55 | 43 | Not applicable | Not applicable | No |

The older benchmark command compares circular loop against 15 and challenger
against an informational 45. Its success is still accurate for its own table,
but does not mean success on this sheet's margin/exact/bonus questions. The
sheet explicitly says speed never causes failure or affects the grade. Treat
the provided optimum values as sheet criteria, not optima proven by this audit.

## Practice-pack verification

The companion pack contains 144 unique cards, nine in each of 16 topics, with
three cards at each difficulty and prompt/criteria/follow-up fields. Local
links resolve. Both reproduction code blocks were executed successfully, and
the live-coding tables were checked against the actual linear and restricted
schedules. The final expansion adds eleven build stages, six worked traces,
twelve mutation cases, and a calibrated answer rubric. All six trace scenarios
were checked against current code: normal and restricted state/output, competing
reservations, three swap-capacity variants, cascading cancellation with a larger
feasible alternative, and priority/restricted route choices with deduplication.
The mutation cases distinguish source-based predictions from executed mutant
tests. The final pass reran all 67 tests, flake8, strict mypy, and the bundled-map
benchmark successfully. These checks verify the preparation material and
unchanged code baseline, not learner mastery.

## What to resolve before a real defense

1. Verify the official Vogsphere repository contains the intended revision.
   Do not assume a successful GitHub push submits to Vogsphere.
2. Resolve permitted file scope. The sheet says only requested files; the
   subject also has root-file placement wording. Keep study material accessible,
   but agree the submission layout rather than deleting it blindly.
3. Be able to justify the object boundaries and small functional helpers.
   Do not add artificial inheritance just to claim “more OOP.”
4. Practice the exact usage-display task under ten minutes, with real execution
   and a demonstration. A spoken design alone cannot pass that live item.
5. Demonstrate visualization in a terminal with color enabled; colorless
   redirected output is deliberate, not the visual demo.
6. If pursuing all performance checkboxes, optimize the circular loop first,
   priority puzzle next, and challenger separately. Preserve replay validity.

No optimization or live-task implementation was silently made during this
review. Preparation should reflect the code the learner will actually defend.
