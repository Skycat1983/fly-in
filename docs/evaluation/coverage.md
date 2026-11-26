# Source and process coverage map

This map prevents a voice session from treating pathfinding as the entire
project. Symbols are more durable than line numbers. An examiner should open
the actual file before asking about a mutation, and select neighboring helpers
for follow-up if the learner's answer skips a boundary.

All production Python modules in the audited tree are listed below. The bank
covers their responsibilities; it is not a claim that every possible statement
mutation has an independently executed oracle. Code-specific predictions should
be verified when they are used.

| Source | Symbols or responsibilities | Cards |
| --- | --- | --- |
| [main.py](../../main.py) | main, argparse, exception boundaries, output choice, __main__ | REQ-M01; CLI-E01–A03; DEV-M02 |
| [graph.py](../../graph.py) | aliases, Graph constructor, get_hub/get_neighbours/get_connection | GR-E01–A03; PY-E01 |
| [route_finder.py](../../route_finder.py) | initialization, movement cost, shortest path, exclusions/candidates | DIJ-E01–A03; PRI-E01–A03; FLT-E03/M01/A01 |
| [fleet_planner.py](../../fleet_planner.py) | constructor, choose_schedule, assignment, tie/fallback | FLT-E01/E02/M02/M03/A02/A03 |
| [simulator.py](../../simulator.py) | MoveProposal fields/output_name, Drone methods, Simulator methods | OOP-E01/M03; DRN-E01–A03; SCH-E01–A03 |
| [formatting.py](../../formatting.py) | format/parse_movement, format_value dispatch, mapping/sequence recursion, hub/link display | PY-A02; CLI-M01; VIS-A01; OOP-M03 |
| [schedule_validator.py](../../schedule_validator.py) | domain error, token parser, link lookup, replay move, validate | VAL-E01–A03; GR-M03; DRN-M02; SCH-A01 |
| [terminal_renderer.py](../../terminal_renderer.py) | COLORS, constructor/indexes, _text, _hub_label, _frame, play | VIS-E01–A03; CLI-A02; LC-01 |
| [benchmark.py](../../benchmark.py) | REQUIRED_TARGETS, OPTIONAL_REFERENCES, main/exit statuses | REQ-M02; PERF-E01–A03; VAL-M03 |
| [parse/models.py](../../parse/models.py) | enums and every map dataclass, defaults, all_hubs | OOP-E01–A03; PY-A01; GR-E01 |
| [parse/errors.py](../../parse/errors.py) | InputFormatError inheritance | SYN-E02; OOP-A01 |
| [parse/syntax.py](../../parse/syntax.py) | parse_integer, parse_optional_integer, split_metadata | SYN-E01–A03; PY-M01 |
| [parse/records.py](../../parse/records.py) | aliases, RecordParser dispatch and every record/metadata converter | PAR-M01; SYN-E01/M02/M03/A02; OOP-E03 |
| [parse/parser.py](../../parse/parser.py) | InputParser init, _read_lines, parse/match/assembly | PAR-E01/E02/M01/M03/A01/A03 |
| [parse/validation.py](../../parse/validation.py) | located type aliases, validate_map relationships/capacities | PAR-E01/E03/M02/A01; SYN-M03 |
| [parse/__init__.py](../../parse/__init__.py) | public imports and __all__ | PAR-A02; DEV-A01 |
| [parse/parse_data.py](../../parse/parse_data.py) | historical imports/aliases, compatibility boundary | PAR-A02; OOP-A03 |

## Tests and evidence sources

| File or group | Purpose to explain | Practice connection |
| --- | --- | --- |
| test_parser.py | map parsing, typed metadata, source errors, helper mutation | SYN/PAR; VAL-E02 |
| test_graph.py | lookup identity and bidirectionality | GR-M01/M03 |
| test_route_finder.py | cost, blocked/unreachable, ties, exclusions, candidate ordering | DIJ/PRI/FLT |
| test_drone.py | isolated transitions, delivery termination | DRN-E02/A03 |
| test_simulator.py | exact schedules, capacities, transit and CLI output | SCH; CLI-E02; REQ-M03 |
| test_fleet_planner.py | fork improvement and exact chosen CLI result | FLT-M02/M03 |
| test_schedule_validator.py | independent replay and deliberate invalid output | VAL-E01/E02/M02/A02 |
| test_formatting.py | recursive inspection and movement protocol parsing | PY-A02; CLI-M01 |
| test_terminal_renderer.py | TTY/plain output, colors, pending transit, interrupt/delay | VIS; CLI-A01 |
| test_edge_cases.py | malformed files, error statuses, swaps, merging, restricted contention | PAR/SCH/VAL; DEV-M03 |
| test_benchmark.py | required versus optional target failures and invalid output | PERF-E03; VAL-M03 |
| tests/fixtures/wide_route.txt | capacities two, three drones, expected three-turn schedule | SCH-E02/E03; VAL-A01 |
| examples/*.txt | minimal linear/restricted demonstrations | DRN; CLI; LC-01 |
| maps/easy, medium, hard, challenger | measured behavior across topology/zone/capacity | FLT-A02; PERF-E03/A01 |

Test paths are relative to the repository root. Open assertions and fixtures,
not just test names; a passing test may establish less than its title suggests.

## Process coverage

| Artifact/process | Practice |
| --- | --- |
| Makefile and requirements.txt | DEV-E01/E02/M01; inspect install/run/debug/clean/lint |
| .gitignore, working tree, commits/remotes | DEV-E03/A03; official submission versus practice copy |
| Root README and AI disclosure | DEV-A02; evaluate content and attribution |
| Learning guide and progress checkpoints | REQ-E03; distinguish historical design from current code |
| Evaluation sheet and changed benchmarks | REQ-M02; PERF-E03; audit matrix |
| Live modification, demonstration, tests | LC-01; CLI-A02; VIS-A01 |
| Hypothesis → minimal failure → fix → regression | DEV-M03; VAL-A01/A03 |

## Coverage is not mastery

For a second pass through this map, use the eleven stages in
[build-rehearsal.md](build-rehearsal.md). [Worked traces](worked-traces.md)
exercise scheduler and search state; the [mutation lab](mutation-lab.md)
connects parser, graph, routing, drone, scheduler, validator, planner, and CLI
changes to distinguishing witnesses. The [answer rubric](answer-rubric.md)
adds common misconceptions and transfer questions across the other modules.

Mark a topic practiced only after the learner attempts it. One correct definition
does not establish code-tracing or design skill. Rotate easy, medium, and advanced
formats, record misconceptions, and revisit them with changed inputs. Advanced
extensions are useful learning, but failure to solve an unrequested extension
must not be presented as failure of a mandatory sheet item.
