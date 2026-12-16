# How the program runs

Current behavior, using `make run` (equivalent to
`python3 main.py maps/easy/01_linear_path.txt`). This page follows execution
order. For goals and history, see [progress](docs/progress/README.md).

## From input to route

1. **`main.py` receives a map path.** It accepts optional `--visualize` and
   `--delay SECONDS` flags. Missing paths or invalid arguments print usage and
   exit with code 2. `--help` prints the available options.
2. **`InputParser.parse()` reads the file.** It ignores comments and blank
   lines, turns records into typed hubs and connections, validates the map,
   and returns a `MapDefinition`. File or format errors print to stderr and
   exit with code 1.
3. **`Graph(map_data)` indexes the map.** Hub names point to `Hub` objects;
   each connection is available from either endpoint. This is the topology
   used for route lookup.
4. **`RouteFinder(graph).find_candidate_paths()` plans routes.** Dijkstra's
   algorithm explores hubs by lowest known cost. Entering a normal or
   priority hub costs 1 turn; restricted costs 2; blocked hubs are skipped.
   Equal-cost routes prefer more priority-hub entries. The search compares
   `(travel_cost, -priority_count)`: smaller time wins first, then more
   priority visits. Predecessor links reconstruct the best route.
   The finder retries with one connection of that route excluded to collect alternatives. It returns an
   empty candidate list if the end cannot be reached.

## From route to output

5. **`FleetPlanner.choose_schedule(candidates)` tries two plans.** One puts
   every drone on the best route; the other spreads drones across candidates
   in order. Each plan is simulated separately. The planner keeps the valid
   result with fewer turns, using the shared plan on a tie.
6. **`Simulator` in `simulator.py` creates the drones.**
   Every drone starts at the start `Hub` with `route_index = 0`. An empty
   route produces an error. `traverse()` accepts one shared route;
   `traverse_routes()` accepts a route assigned to each drone.
7. **One loop iteration schedules one turn, in four steps:**
   1. Each undelivered drone proposes its next move on its assigned route
      without changing state.
   2. `_choose_moves` asks `_find_conflicts` to project all proposed moves together, allowing departures
      to free hub space in the same turn, including valid swaps. It removes
      conflicting optional moves and recomputes counts until capacities fit.
      Required restricted arrivals are protected; otherwise drones furthest
      along their route take precedence, then lower drone IDs.
   3. It applies all accepted moves together. Rejected proposals wait.
   4. It adds 1 to `turn_counter` and formats one line containing the accepted
      movements in drone-ID order. Waiting drones are omitted.
8. **Delivery ends the loop.** When every drone is at the last route entry,
   there are no proposals. The simulator returns its lines; `main()` prints
   them and exits with code 0. With `--visualize`, `TerminalRenderer.play()`
   instead shows the initial state and replays each movement line, using the
   token parser shared with `ScheduleValidator`. It draws colored hub labels,
   waiting/delivered drones, and transit destinations. A turn with no accepted
   move reports an error.

For the default two-drone map, each turn ends in these positions:

| Turn | D1 | D2 | Output line |
| ---: | --- | --- | --- |
| Start | `start` | `start` | — |
| 1 | `waypoint1` | `start` | `D1-waypoint1` |
| 2 | `waypoint2` | `waypoint1` | `D1-waypoint2 D2-waypoint1` |
| 3 | `goal` | `waypoint2` | `D1-goal D2-waypoint2` |
| 4 | `goal` | `goal` | `D2-goal` |

For `examples/one_drone_restricted.txt`, the turn lines are
`D1-start-restricted`, `D1-restricted`, and `D1-goal`. During the first turn,
the drone's `location` is the connection and its route index still points to
`start`. Its destination hub is reserved so arrival can happen on the next
turn. Arrival releases the connection immediately. A follower can begin
crossing on that very turn. If a necessary departure fails, `ScheduleConflict`
discards the trial and the simulator retries from scratch with earlier
reservations. A failed spread trial leaves the shared plan available.

**Current boundary:** assignment compares only two plans: everyone on the
best route, or one round-robin spread. Candidate discovery is limited to
excluding one best-route connection at a time. Priority preference applies to
route search and candidate ordering; the fleet planner still chooses between
its two plans by completion turns. Visualization is a hub list rather than a
coordinate-based network drawing.

`make test` also replays the generated lines for all supplied maps with
`ScheduleValidator`. This checks movement and capacity rules separately from
the simulator; it does not run during normal CLI output.

`make benchmark` performs the same independent replay and checks completion
turns against required-map targets. The challenger reference is informational.
