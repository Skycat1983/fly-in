# Fly in implementation talking points

Use these points to explain the recent changes and demonstrate how they work.
The program produces valid schedules for all ten supplied maps and meets the
nine required turn targets. Its route and fleet planning remain bounded
heuristics; meeting those targets does not prove global optimality.

## Explain the execution flow

- The parser validates a map and creates typed hubs and connections. `Graph`
  indexes them for lookup in either direction.
- `RouteFinder` chooses routes. `FleetPlanner` compares putting every drone on
  one route with distributing them across candidates. `Simulator` resolves
  capacity conflicts and produces one movement line per turn.
- A route describes where a drone intends to go. A schedule describes when
  each drone actually moves, including delays from shared capacity.
- `ScheduleValidator` checks the completed output independently of simulator
  state. `TerminalRenderer` replays it for display.

## Explain the benchmark and validator

- The benchmark combines two questions: does the output obey the movement
  rules, and how many turns does it take to deliver every drone?
- The validator reconstructs positions from the output and checks adjacency,
  hub and link capacities, restricted transit, and complete delivery. It does
  not call the simulator's move-selection logic.
- Sharing token parsing with the renderer keeps the output syntax consistent;
  movement and capacity checks remain separate from simulation.
- `make benchmark` fails on invalid output, input errors, or a missed required
  turn target. The challenger's 45-turn reference is informational, though its
  schedule must still be valid.
- Current turns are easy **4 / 4 / 4**, medium **8 / 15 / 7**, and hard
  **13 / 16 / 26**, in filename order. The optional challenger takes **55**.

## Explain priority preference

- Normal and priority hubs both take one turn to enter. Restricted hubs take
  two turns; blocked hubs cannot be entered.
- Previously, route search compared travel time alone. Now it compares
  `(travel_cost, -priority_count)` so equal-cost routes prefer more priority
  hub entries.
- Python compares tuples left to right. `(3, -2)` beats `(3, -1)` because both
  routes take three turns and the first visits more priority hubs. `(2, 0)`
  beats both because travel time is the first criterion.
- `distances` stores travel time, `priority_counts` stores priority visits,
  and `previous` records the predecessor used to reconstruct the chosen path.
  These dictionaries reset at the start of each search.
- `heapq` is a min-heap: it removes the smallest queued score first. Entries
  are `(travel_cost, -priority_count, hub_name)`; the name makes otherwise tied
  queue entries deterministic.
- Every movement increases travel time, so taking a cycle to collect more
  priority visits cannot improve the score. Dijkstra can still settle hubs
  in order of their best score.
- Alternative routes use the same preference before applying the candidate
  limit. The fleet planner still compares schedules by total completion turns.
- Tests show the preference works when hub names are swapped, after routes
  merge, and when alternatives are truncated. A shorter normal route still
  wins over a longer priority route. Supplied-map turn counts are unchanged.

## Explain terminal playback

- `TerminalRenderer` is a separate class receiving the parsed map and the
  generated movement lines. It does not choose routes or resolve capacities.
- It starts every drone at the start hub, displays turn zero, and then applies
  each movement line. Missing tokens mean the drone stays where it was.
- Restricted transit is displayed on a connection, with its destination
  inferred from the previous position. This works regardless of how the
  undirected connection's endpoints were ordered in the input.
- Hub rows show configured colors, zone types, waiting drones, and delivered
  drones. A separate row shows transit; the header shows delivery progress.
- Interactive terminals redraw in place. Redirected output retains plain
  frames without delays. `NO_COLOR` disables color; `TERM=dumb` disables
  animation. A `finally` block restores the cursor, including after Ctrl-C.
- The default CLI still prints movement tokens. This first visualization is
  a hub list; it does not draw the map using coordinates.

## Demonstrate the changes

Run from the repository root:

```sh
# Show the machine-readable schedule.
python3 main.py maps/easy/02_simple_fork.txt

# Watch both fork branches deliver four drones in four turns.
make visualize MAP=maps/easy/02_simple_fork.txt

# Show the connection turn followed by restricted-hub arrival.
python3 main.py examples/one_drone_restricted.txt --visualize --delay 0.8

# Verify behavior, style and types, then supplied-map targets.
make test
make lint
make benchmark
```

On 2026-11-24, all 53 tests, lint, type checks, and required benchmark targets
passed. The priority puzzle demonstrates priority hubs, while the focused
route tests demonstrate equal-cost tie-breaking specifically.

## Explain the Python constructs

- `frozenset((a, b))` represents an undirected connection: `{a, b}` and
  `{b, a}` compare equal. It is immutable and hashable, allowing dictionary
  keys. It does not persist beyond a function automatically; its lifetime
  depends on references to it, like other objects.
- `max_paths=3` caps returned routes, including the best route. It bounds the
  choices passed to assignment, but the current discovery loop can still
  search once for every link in the best route.
- `zip(best, best[1:])` pairs adjacent hubs. For `[start, middle, end]`, it
  produces `(start, middle)` and `(middle, end)`.
- `tuple[str, ...]` means a tuple containing any number of strings. The dots
  are type notation here, not omitted code. Tuples let complete routes serve
  as dictionary keys for deduplication.

## State the remaining work

1. Expand malformed-input and CLI-error coverage, plus scheduling cases with
   merging routes, opposing traffic, and competing restricted arrivals.
2. Write the required root README with setup, example input/output, algorithms,
   visualization instructions, resources, and AI-use disclosure.
3. Review the final code, docstrings, and learning comments against the project
   subject; rehearse the demo and explain the implementation unaided.

Further route enumeration, capacity-aware fleet assignment, challenger
optimization, and a coordinate-based renderer are possible improvements.
The current passing benchmarks do not establish behavior on every unseen map.
