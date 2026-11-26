*This project has been created as part of the 42 curriculum by helaouta.*

# Fly-in

## Description

Fly-in routes a fleet of drones from a start hub to an end hub through a
bidirectional network. It seeks short completion times while respecting hub
capacity, connection capacity, blocked zones, and two-turn restricted travel.
It prints a schedule or replays it as a colored terminal visualization.

The implementation uses Python's standard library for execution and tests.
Graph indexing, route search, and scheduling are implemented locally without
external graph libraries. All nine supplied required maps meet the older subject
reference turn targets. The optional challenger completes in 55 turns; its reference is
45. These results do not prove globally optimal schedules on arbitrary maps.

Start with the [learning guide](docs/learning/README.md) for a step-by-step
explanation of the project and its Python concepts. For interactive practice,
use the [voice examiner pack](docs/evaluation/README.md) and the
[evaluation-sheet audit](docs/evaluation/audit.md).

## Instructions

Use Python 3.10 or later. Development checks were run with Python 3.11.3.
From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
make install
make run
```

`make install` installs flake8 and mypy. The simulation itself needs no third
party packages. No compilation is required. Choose a map with either command:

```sh
make run MAP=maps/easy/02_simple_fork.txt
python3 main.py maps/easy/02_simple_fork.txt
python3 main.py --help
```

The CLI requires one map path. It returns 0 on success, 1 for file, map, or
scheduling errors, 2 for usage errors, and 130 when visual playback is
interrupted. Errors go to stderr; default stdout contains only movement lines.

| Command | Purpose |
| --- | --- |
| `make install` | Install development dependencies |
| `make run MAP=path` | Print a schedule |
| `make visualize MAP=path` | Replay a schedule in the terminal |
| `make debug MAP=path` | Run under Python's pdb debugger |
| `make test` | Run the unittest suite |
| `make benchmark` | Replay all supplied schedules and check turn targets |
| `make lint` | Run flake8 and the subject's required mypy flags |
| `make lint-strict` | Run flake8 and mypy in strict mode |
| `make clean` | Remove Python and analysis caches |

Set `PYTHON=python3.10` or another interpreter when invoking make if needed.

## Example input and output

The supplied `examples/one_drone_restricted.txt` contains:

```text
nb_drones: 1
start_hub: start 0 0
hub: restricted 1 0 [zone=restricted]
end_hub: goal 2 0
connection: start-restricted
connection: restricted-goal
```

Running `python3 main.py examples/one_drone_restricted.txt` prints:

```text
D1-start-restricted
D1-restricted
D1-goal
```

The first turn places D1 on the connection, the second completes its mandatory
arrival, and the third delivers it. Each output line is one turn. Multiple
movements are separated by spaces; waiting drones are omitted.

Maps begin with a positive `nb_drones` count and define exactly one start and
end. Names must be unique and contain neither spaces nor dashes. Coordinates
are integers, including negative values; they describe placement rather than
movement cost. Connections must reference previously defined hubs and cannot
be duplicated in either direction. Blank lines and `#` comments are ignored.

Hub metadata supports `zone`, `color`, and `max_drones`. Connection metadata
supports `max_link_capacity`. Metadata order is arbitrary. Normal zones and
capacity one are the defaults. Start/end capacity metadata is ignored because
both endpoints have unlimited occupancy. Unknown metadata is retained as
extension data. Invalid syntax, zone types, and regular-hub/link capacities
produce parsing errors.

## Algorithm explanation

The main components are `InputParser`, `RecordParser`, `Graph`, `RouteFinder`,
`FleetPlanner`, `Drone`, `Simulator`, `ScheduleValidator`, and `TerminalRenderer`.
Typed dataclasses represent the input and movement proposals. Small shared
functions handle text formatting and syntax conversion.

1. **Parse and index.** The parser builds a typed map and checks its records
   and relationships. `Graph` stores hub and adjacency dictionaries; each
   undirected link is accessible from both endpoints.
2. **Find routes.** Dijkstra's algorithm uses `heapq` with the cost of entering
   a destination: normal/priority = 1, restricted = 2, blocked = inaccessible.
   Scores compare `(travel_cost, -priority_count)`. Travel time wins first;
   equal-cost routes prefer more priority entries. Predecessors reconstruct
   the chosen route. The finder then excludes each link of the best route in
   turn and reruns the search to discover alternatives. It deduplicates and
   sorts them, returning at most three routes by default.
3. **Choose a fleet plan.** One trial puts all drones on the first route.
   Another distributes drones round-robin across the candidates. The planner
   keeps the valid schedule with fewer completion turns and uses the shared
   plan on a tie. A stuck spread trial falls back to the shared route.
4. **Schedule simultaneous moves.** Every undelivered drone proposes a move.
   The simulator projects all proposals together, counting departures, arrivals,
   restricted destination reservations, and shared link usage. It repeatedly
   removes a conflicting optional move until capacities fit. Required restricted
   arrivals are protected; otherwise drones further along their route take
   precedence, then lower IDs. Recomputing after removal accounts for a canceled
   departure no longer freeing space. Accepted moves are applied together.
5. **Validate or display.** The independent validator reconstructs positions
   from printed movements and checks adjacency, capacities, transit, and delivery.
   Tests and benchmarks use it. The renderer shares token parsing, but only
   displays the schedule; it does not decide moves or enforce scheduling rules.

Restricted entry occupies a connection on its first turn and arrives on the
next. The scheduler reserves destination capacity so the drone cannot be held
in transit. Connection capacity is counted on both transit and arrival turns.
Start and end occupancy are unlimited. A schedule ends when all drones arrive;
a turn with no possible accepted move reports a stuck schedule.

### Complexity and limits

Let V be hubs, E connections, D drones, L links in the best route, and T turns.
One heap-based search takes O((V + E) log V) on this simple graph. Candidate
search performs at most L + 1 such searches, plus route storage and sorting;
it does not enumerate all simple paths. Search state resets for each trial.
Candidate routes are reused by both fleet plans; there is no persistent cache
across program runs.

Move selection sorts at most D proposals and may recompute projected counts
up to D times, giving O(D² + D log D) work per turn in the worst case. Normal
turns without conflicts need one projection pass. Storing the schedule costs
up to O(TD) movement tokens, in addition to graph and route data. Visualization
also holds that completed schedule before playback and scans hubs and drones
for each frame. Large fleets therefore increase both computation and output
memory; there is no hard-coded fleet limit.

The scheduler protects validity but does not maximize the number of moves in
every possible turn. Candidate discovery and the two assignment trials can
miss faster allocations. Arbitrary manually assigned routes can still deadlock;
the fleet planner's shared-route fallback protects the production plan from a
failed spread trial. These are opportunities for further optimization.

## Visual representation

```sh
make visualize MAP=maps/easy/02_simple_fork.txt
python3 main.py examples/one_drone_restricted.txt --visualize --delay 0.8
```

The renderer shows the initial state and each turn: colored hub labels, text
zone types, waiting and delivered drones, delivery counts, and connections
occupied in restricted transit. This makes queues and the two-turn movement
rule visible without reading individual output tokens.

Interactive terminals redraw in place. `--delay` controls seconds between
frames (default 0.3; zero is immediate). It must be finite and non-negative.
Ctrl-C stops playback and restores the cursor. `NO_COLOR=1` disables color.
Redirected output and `TERM=dumb` retain plain frames without sleeps or cursor
controls. Common color names use ANSI approximations; arbitrary custom names
receive a stable color approximation. The display is a hub list, not a graph
laid out by coordinates. Large maps may need a taller terminal or redirected
output to inspect every row.

## Verification

The suite covers parsing errors, CLI failures, priority ties, simultaneous
moves, opposing traffic, restricted reservations, independent schedule replay,
benchmark exit statuses, and terminal playback. See the [review checkpoint](docs/progress/2026-11-24-submission-review.md) for the latest results.

| Map group in filename order | Turns | Targets |
| --- | --- | --- |
| Easy | 4 / 4 / 4 | ≤6 / ≤8 / ≤6 |
| Medium | 8 / 15 / 7 | ≤12 / ≤15 / ≤12 |
| Hard | 13 / 16 / 26 | ≤30 / ≤35 / ≤45 |
| Optional challenger | 55 | 45 reference |

The supplied [evaluation sheet](fly-in-evaluation.md) uses a different optimum
and margin table: circular loop currently misses its +25% margin, circular loop
and priority puzzle miss exact optimum, and challenger misses its 43-turn bonus.
The sheet explicitly makes speed non-failing. See the
[evaluation audit](docs/evaluation/audit.md) for evidence and human review items.
The table above and `make benchmark` retain the earlier subject targets.

`make benchmark` exits unsuccessfully if a schedule is invalid, an input fails,
or a required map exceeds its target. Exceeding the optional reference alone
is not a failure. Evaluation may use unfamiliar maps.

## Resources

- The 42 Fly-in subject, version 1.6, defines movement, input, output, and
  submission requirements. Its local PDF is excluded from Git.
- [Python heapq documentation](https://docs.python.org/3/library/heapq.html)
  explains the min-heap used by route search.
- [Python argparse documentation](https://docs.python.org/3/library/argparse.html)
  describes the CLI parser used for map paths and visualization options.
- [Python unittest documentation](https://docs.python.org/3/library/unittest.html)
  describes the test framework used for behavioral regression checks.
- [Execution walkthrough](meta.md), [documentation](docs/README.md), and
  [talking points](docs/talking-points.md) explain the implementation and demo.

### AI use

OpenAI Codex assisted with code explanations, implementation, tests, and
repository documentation. In the documented work, this includes independent
schedule validation, benchmark reporting, priority-route tie-breaking, terminal
playback and CLI options, parser edge cases, and simultaneous-move corrections.
It also drafted the README, progress checkpoints, talking points, and the
concept-by-concept learning guide, evaluation-sheet audit, and voice-practice
question bank, and ran
local tests and static checks. AI assistance extended to implementation code,
not only editing prose. The learner remains responsible for understanding the
submitted code and explaining or modifying it during peer review. Automated
checks do not replace peer review or the learner's own preparation.
