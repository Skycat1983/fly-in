# Fly in implementation talking points

Start with the [class guide](../overview.md), then follow [one execution](../meta.md).
Use [worked traces](evaluation/worked-traces.md) for questions about individual
turns and the [examiner pack](evaluation/README.md) for a mock review.

## A one-minute explanation

“I read a map once and index each connection in both directions. Dijkstra
finds the cheapest route for one drone. A whole fleet might finish sooner
by splitting up, so I also look for alternatives and simulate two assignments
when possible. Each turn, I collect proposals before moving anyone. That lets
a drone use space another drone frees during the same turn. I print the
shorter successful schedule. In tests and benchmarks I replay those printed
movements independently to check that the schedule obeys the map.”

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
  turn target. PDF v3.1 allows at most `optimum * 5 // 4` turns on each
  required map. Circular Loop has optimum 10, so 12 passes and 13 fails.
- Observed turns in filename order are **4 / 4 / 4**, **8 / 10 / 6** and
  **13 / 16 / 26**. The optional challenger takes **43**. All match the
  published optima. The bounded search can still miss a better assignment
  on a new map.

## Walk through the hardest turn

For two drones sharing a capacity-one restricted crossing, write this down.

```text
D1-start-restricted
D1-restricted D2-start-restricted
D1-goal D2-restricted
D2-goal
```

**Why can D2 move on turn two?** D1 must arrive and releases the link.
D2 uses the link now and needs the hub next turn. D1 leaves on turn three.

**Where is that decided?** In [simulator.py](../simulator.py), `_run` collects
proposals. `_find_conflicts` checks current occupancy and next-turn reservations.
Counter union takes the larger count per hub. One occupant and one future
reservation fit because they refer to different turns. `_choose_moves`
removes one conflicting optional move and recomputes. A canceled departure
can block an arrival elsewhere.

**What if D1 cannot leave?** A required arrival cannot wait. If the trial
cannot finish, `ScheduleConflict` triggers a fresh run that reserves the hub
as soon as transit starts. No partial trial reaches stdout. A spread plan
that still conflicts loses to the shared plan. An invalid route propagates
as an error.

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

The priority puzzle demonstrates priority hubs, while the focused
route tests demonstrate equal-cost tie-breaking specifically.

## Explain the Python constructs

- `__doc__` gives argparse the module description. `metavar` names the
  argument in help. `math.isfinite` rejects infinity and NaN as delays.
- A bare `*` in a signature makes following parameters keyword-only.
  In a call, `*key` expands a pair into two endpoint arguments.
- The walrus operator in `_run` saves each proposal while checking for
  delivery, so each drone is asked once per turn.
- In Dijkstra, infinity means unreached, `previous` reconstructs the route,
  and a visited hub can be skipped if a stale heap entry appears.
- [Typing guide](typing-review.md) explains the aliases, named tuple ordering
  and how `ReplayState.copy()` isolates the next turn.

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

## Explain the simultaneous movement correction

- Two drones may swap full adjacent hubs when their link has capacity two.
  Checking each arrival before either departure incorrectly rejects both.
- The scheduler now projects all moves together and removes conflicting optional
  moves until capacities fit. It recomputes counts after each removal, because
  a canceled departure no longer frees a slot. Restricted arrivals are protected.
- This handles valid swaps without claiming an optimal move selection for every
  topology. The shared-route fallback still protects against a stuck spread.

## State the remaining work

1. Work through the learning guide, predicting the examples before running them.
2. Rehearse the demo and explain the code unaided, including the tuple score,
   simultaneous conflict pruning, and the distinction between routes and schedules.
3. Obtain peer review and confirm evaluation-specific requirements, including
   interpretation of the subject's root-file placement wording.

Further route enumeration, capacity-aware fleet assignment, and a coordinate-based renderer are possible improvements.
The current passing benchmarks do not establish behavior on every unseen map.
