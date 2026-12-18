# Fly-in from the first argument to the last delivery

**How can four drones finish in four turns when each route takes three turns and all four drones share the first link?** Follow that question through one real run. Along the way, keep track of who owns the map, who decides where to go, and who decides when a drone can move.

## Using this guide in voice mode

Give voice mode this file and start with the following prompt.

> Walk me through Fly-in one numbered section at a time. Start by asking me to describe the problem. Before each handoff, ask me to predict which object gets created next, what it receives and what it returns or changes. Wait for my answer. Correct specific gaps using the running example, then ask me to connect the detail back to the fleet's finishing time. Read identifiers as ordinary words. For tables or code, describe one turn at a time and let me predict the next one. Finish with the closed-book rehearsal.

For a shorter session, start at section 6 with the two routes below. Each **Pause** question has its answer in the following paragraph.

## 1. Start the program with a concrete map

Run this from the repository root.

```sh
python3 main.py maps/easy/02_simple_fork.txt
```

The [fork map](maps/easy/02_simple_fork.txt) gives us four drones and five hubs. Each line in this sketch represents a connection usable in either direction.

```text
                     path_a
                   /        \
start ——— junction            goal
                   \        /
                     path_b
```

Two drones can cross the first link per turn. Two can occupy the junction. Each branch hub holds one drone and each remaining link carries one per turn. Start and goal have unlimited space. All entries here cost one turn.

**Pause. Could all four finish by turn three?**

Only two can leave start on turn one. The second pair can leave on turn two at the earliest, then needs two more moves. Four turns is a lower bound. If we produce a legal four-turn schedule, we've proved it's optimal for this map. That argument depends on this particular bottleneck.

In [main.py](main.py), running the file directly reaches `raise SystemExit(main())`. Python calls `main()` first. Its return value becomes the process exit code. An `argparse.ArgumentParser` reads the arguments and converts the map argument to a `Path`. Visualization defaults to off. The delay must be finite and non-negative.

Here is the whole successful run in five calls, with the final printing loop left out.

```python
map_data = InputParser(path).parse()
graph = Graph(map_data)
route_finder = RouteFinder(graph)
candidates = route_finder.find_candidate_paths()
turn_lines = FleetPlanner(map_data, graph).choose_schedule(candidates)
```

The first two calls describe the world. The third and fourth work out possible journeys for one drone. The fifth runs whole fleets through that world and returns the winning schedule. We'll step inside each call and come back to this same sequence.

## 2. Turn a file into objects

[InputParser](parse/parser.py) stores the path and constructs a [RecordParser](parse/records.py). Its constructor builds a dictionary mapping record names to parsing methods. At this point the file is still closed.

Calling `parse()` creates local containers for this read. As the loop requests items from the `_read_lines()` generator, it opens the UTF-8 file, strips comments and whitespace, skips empty lines and yields each remaining line with its original number. The opening comment makes `nb_drones: 4` the first meaningful record on physical line two.

`RecordParser.parse()` splits at the first colon and looks up the method for the label. Follow three records through the [syntax helpers](parse/syntax.py) and [model definitions](parse/models.py).

- **Drone count.** The count handler checks for a single positive integer and creates `DroneCount(count=4)`. Four is still just a number. The first actual drone will appear inside a simulation.
- **Junction.** For `hub: junction 1 0 [color=yellow max_drones=2]`, the handler separates the bracketed metadata, parses the coordinates into `Position(1, 0)`, and creates `HubMetadata` with yellow, normal movement and capacity two. A `Hub` ties those objects to the name and `HubKind.REGULAR`.
- **First link.** For `connection: start-junction [max_link_capacity=2]`, the handler creates `ConnectionMetadata` with capacity two and a `Connection` holding the two endpoint names and that metadata.

`HubKind` identifies a hub's role as start, regular or end. `ZoneKind` describes entry rules. These are enum members reused across records. A regular hub can be restricted, for example. Coordinates and colors describe the map, while the zone determines travel cost.

**Pause. Why does the number two appear twice around the junction?**

The link limits crossings during a turn. The hub limits how many drones can be there when the turn ends. If the junction held only one, widening the incoming link alone wouldn't let both drones stay there on turn one.

Back in `InputParser.parse()`, a `match` statement sorts each returned object by type and hub kind. It checks record order and duplicate special records. The syntax `case DroneCount():` matches an existing object. It doesn't call the constructor again.

## 3. Decide whether the map makes sense

After the loop, the parser checks for the count and both endpoints. It constructs a frozen `MapDefinition` containing the integer count, start hub, tuple of regular hubs, end hub and tuple of connections. For this file that's four drones, three regular hubs and five connections.

The parser also collected pairs of line numbers and records. [validate_map](parse/validation.py) uses these to report problems such as duplicate hub names, unknown endpoints and duplicate links. A connection can have perfectly valid syntax yet refer to a missing hub. Seeing the whole file makes that check possible.

**Pause. Does a successful parse guarantee delivery?**

No. A well-formed graph can still leave the goal unreachable. The parser hands the validated map back to `main()` as `map_data`. The temporary line numbers have served their purpose. Reachability will be settled by route search.

## 4. Index the same objects for travel

`main()` constructs [Graph](graph.py) with that map. The graph retains `map_data` and builds two dictionaries.

- `hubs_by_name["junction"]` retrieves the existing junction hub.
- `adjacency_by_name["junction"]["path_a"]` retrieves the connection between those hubs.

Each link is stored under both directions. The following expression is true.

```python
graph.get_connection("start", "junction") is graph.get_connection("junction", "start")
```

**Pause. Why does object identity matter later?**

Both lookups give the same connection with the same stored endpoint order. When the simulator counts link use by those endpoints, traffic in either direction draws on one capacity allowance. The route finder can also ask `get_neighbours("junction")` for start, path A and path B without scanning every connection.

We now have a map and a convenient way to query it. No journey has been chosen and no clock has started.

## 5. Find the first route, then look for alternatives

`main()` constructs [RouteFinder](route_finder.py) with the graph. Calling `find_candidate_paths()` starts with `find_shortest_path()`. Each search initializes four containers.

| State | Question it answers |
| --- | --- |
| `distances` | How many turns is the best journey found to this hub? |
| `priority_counts` | How many priority entries does that journey include? |
| `previous` | Which hub did we come from on that journey? |
| `visited` | Which hubs have had their best score finalized? |

Start has distance zero. All other distances begin at infinity. A min-heap starts with `QueueEntry(0, 0, "start")`. Each pop takes the smallest entry. Already finalized hubs are skipped.

### What makes one journey better?

Entering a normal or priority hub costs one turn. Restricted entry costs two. Blocked neighbors are skipped. A breadth-first search counting links could favor a route with fewer links but more turns. Dijkstra works here because every usable step adds positive travel time.

`RouteScore(distance, negative_priority)` is a named tuple. Python compares its fields in order. A score of `(3, -1)` beats `(3, 0)` because one priority entry wins a time tie. Both beat `(4, -5)`. A `QueueEntry` adds the hub name for deterministic heap ordering when both numbers tie.

### Follow the heap on the fork

1. Pop start. Reaching junction costs one. Record start as its predecessor and push junction.
2. Pop junction. Going back to start would cost two, worse than zero. Both branches get distance two and junction as predecessor.
3. Pop path A first because its name sorts before path B. Goal gets distance three and path A as predecessor.
4. Pop path B. It offers goal the same score. The comparison requires a strict improvement, so the predecessor stays path A.
5. Pop goal. Follow `previous` backward from goal to path A to junction to start. Reverse that list to get the travel order.

**Pause. If both branches cost three, how will the planner ever see path B?**

The first search returns one route. For each adjacent pair on it, the candidate method constructs another `RouteFinder` sharing the graph and excludes that pair as a `frozenset`. This blocks both directions for that search alone.

| Excluded link | Result |
| --- | --- |
| start to junction | No route |
| junction to path A | Route through B |
| path A to goal | Same route through B |

Tuple keys deduplicate the alternatives. The finder orders them by score and route, keeping up to three routes total by default. This run used four finder instances and returns two lists of names.

```python
[
    ["start", "junction", "path_a", "goal"],
    ["start", "junction", "path_b", "goal"],
]
```

This bounded search can miss useful routes. In particular, it keeps only one best result per exclusion. The planner can only assign the candidates it receives.

## 6. Start the first fleet trial

Back in `main()`, [FleetPlanner](fleet_planner.py) receives the same map and graph. Its `choose_schedule()` method needs to know when the **last drone** arrives. A route cost of three describes one drone traveling freely. It says nothing about the time spent waiting behind another drone.

The planner first constructs a [Simulator](simulator.py) and calls `traverse(candidates[0])`. This assigns route A to IDs 1 through 4 and calls `traverse_routes()`. Three [type aliases](routing_types.py) help distinguish the data at each boundary.

| Name | Concrete value or shape |
| --- | --- |
| `Route` | One list of hub names |
| `RoutesByDrone` | A dictionary mapping each integer ID to a route |
| `Schedule` | A list of strings, one per turn |

These aliases describe ordinary Python containers. The simulator checks that every expected ID has a route, each route runs from start to goal, each step has a link and no step enters a blocked hub.

**Pause. If everyone shares one route list, how can D1 be ahead of D2?**

Inside `_run()`, the simulator constructs four separate `Drone(graph, drone_id)` instances. Each starts with its own `location` referencing the start hub, `route_index = 0` and `in_transit_to = None`. The index records progress through the shared list. Moving D1 changes D1's fields. The route stays intact for D2.

The simulator resets its turn counter and starts an empty list of output lines. We're still inside the first call to `choose_schedule()`.

## 7. Watch the scheduler decide a turn

Every turn follows the same sequence. Propose moves from a common starting state, choose a legal set, apply those moves, then record the line.

### Turn one — four requests for two spaces

Each drone calls `propose_move(path)`. D1 looks up the next hub and link in the graph and returns a frozen `MoveProposal`. It references D1, the junction destination, the first link, next index one and no pending arrival. This move is optional. D1 is still at start.

`_choose_moves()` sorts proposals by `(not move.required, -move.drone.route_index, move.drone.drone_id)`. Required arrivals come first because false sorts before true. Larger route indices come next because their negatives are smaller. Lower IDs break remaining ties. Zone priority played its role during routing. Here all four moves are optional and all indices are zero, so the order is D1, D2, D3, D4.

`_find_conflicts()` projects the outcome if all accepted proposals happen. It counts current occupants, subtracts departures, adds arrivals and counts link use. Four would cross a link limited to two and occupy a hub limited to two.

The scheduler scans backward for a conflicting optional move. It drops D4, recomputes, drops D3 and recomputes again. Two now fit. Only then does `apply_move()` update D1 and D2. D3 and D4 keep their old state.

The simulator increments its counter, sorts accepted moves by ID and uses [format_movement](formatting.py) to build `D1-junction D2-junction`. Waiting drones have no token.

### Turn two — why one rejection causes another

**Pause. D1 and D2 both propose leaving junction for A. D3 and D4 both propose entering junction. Which two moves survive?**

At first the projected junction count looks legal. Two leave and two arrive. But the A link and the A hub each allow only one. D2 loses to D1. Now D2 stays at junction. If both incoming drones moved, three would end up there. Recomputing exposes this new conflict and D4 loses to D3.

The surviving line is `D1-path_a D3-junction`. This is why the scheduler checks all departures and arrivals together and recalculates after each rejection. Checking only current free space would also be wrong. It would miss the space D1 frees for D3.

### Finish the shared trial

```text
D1-junction D2-junction
D1-path_a D3-junction
D1-goal D2-path_a D4-junction
D2-goal D3-path_a
D3-goal D4-path_a
D4-goal
```

A delivered drone returns `None` from `propose_move()`. When no proposals remain, the loop ends without adding a blank turn. If proposals exist but none can be accepted, the simulator raises `ScheduleConflict`. Those two cases mean completion and deadlock respectively.

The six strings return to the planner. Nothing has been printed yet.

## 8. Run the second fleet and choose the winner

With only one candidate the planner would return the shared result immediately. Here it assigns routes by `(drone_id - 1) % len(candidates)`. Subtracting one starts the list index at zero. Modulo wraps it back to zero after the last candidate. D1 and D3 get A. D2 and D4 get B.

A second simulator creates four fresh drones. The graph is reused. The first trial's delivered drones stay out of this run.

**Pause. What changes on turn two if turn one looks identical?**

D1 and D2 now leave on separate links for separate hubs. Both departures succeed. D3 and D4 can fill both vacant places at junction. Follow any column down to track one drone.

| After turn | D1 | D2 | D3 | D4 |
| --- | --- | --- | --- | --- |
| 0 | start | start | start | start |
| 1 | junction | junction | start | start |
| 2 | path_a | path_b | junction | junction |
| 3 | goal | goal | path_a | path_b |
| 4 | goal | goal | goal | goal |

The planner compares the number of lines. Four beats six. A tie favors the shared result. If the spread simulation raises `ScheduleConflict` after its retry, the planner keeps the successful shared result.

We reached the four-turn lower bound from section 1. On other maps the planner tries at most these two assignments. A different distribution might finish sooner.

## 9. Take a detour through restricted travel

The fork never puts a drone on a link between turns. To see why the state model allows it, run [the restricted example](examples/one_drone_restricted.txt).

```sh
python3 main.py examples/one_drone_restricted.txt
```

The route is start, restricted, goal. Dijkstra charged two turns to enter restricted. The simulator must now make those two turns visible.

| Output | Location after move | Route index | Pending destination |
| --- | --- | --- | --- |
| `D1-start-restricted` | Connection | 0 | restricted |
| `D1-restricted` | Restricted hub | 1 | None |
| `D1-goal` | Goal hub | 2 | None |

On turn one the proposal's immediate destination is a `Connection`. Its `target_hub` is the eventual arrival hub. The index still identifies the last hub reached. On turn two `propose_move()` sees the pending destination first and creates a required arrival. Applying it advances the index and clears the pending field.

**Pause. Can a follower enter that same link on the turn D1 arrives?**

Yes, subject to capacity. The arrival replaces a reservation already counted. It uses no new crossing allowance that turn. A follower can begin the next crossing while D1 arrives.

Here's the risk when more drones are involved. Suppose the restricted hub holds one drone. D1 arrives now and a follower reserves it for next turn. D1 must leave in time. A bottleneck downstream could prevent that departure.

- The first run uses `pipeline=True`. Current occupancy and new reservations describe different turns. The union of the two Python counters takes the larger count per hub. One now and one next turn can fit a capacity of one.
- If a required arrival cannot fit after optional conflicts are removed, the simulator raises `ScheduleConflict`. It cannot tell a drone already in transit to wait another turn.
- `traverse_routes()` retries the same assignment with `pipeline=False`. A fresh `_run()` recreates the drones and clears the schedule. New reservations now count against current occupancy, so the follower may have to wait before entering the link.

This is a retry of the same routes. The separate decision to compare route assignments belongs to the fleet planner.

## 10. Return to main and check the result

Back on the fork, `main()` receives only the selected lines. This is the complete standard output.

```text
D1-junction D2-junction
D1-path_a D2-path_b D3-junction D4-junction
D1-goal D2-goal D3-path_a D4-path_b
D3-goal D4-goal
```

With `--visualize`, `main()` constructs a [TerminalRenderer](terminal_renderer.py) and calls `play()` with the map's selected schedule and the delay. It shows the initial state and replays the lines. A drone missing from a line stays where it was. Changing the delay affects playback speed only.

**Pause. Who checks that the output alone describes a legal journey?**

Tests and [benchmarks](benchmark.py) can construct a [ScheduleValidator](schedule_validator.py) from the map and call `validate(turn_lines)`. The ordinary CLI skips this independent check. The validator builds its own lookups and initializes a `ReplayState` with positions and pending arrivals. It shares the movement token parser with the renderer and reconstructs each turn without access to the simulator's proposals.

For example, replace `D2-path_b` on turn two with `D2-path_a`. The token still parses, but both drones now try to use the same capacity-one branch. Replay can catch that. It also checks required arrivals and that everyone finishes. Invalid schedules raise `ScheduleValidationError`. A successful replay establishes legality. Our separate lower-bound argument established optimality on the fork.

On success `main()` returns zero. Invalid CLI arguments give code 2. File, format and handled planning errors give code 1 with a message on standard error. An unreachable goal leads to an empty candidate list and the planner reports that no route reaches the end hub. Interrupting visualization returns 130.

## Closed-book rehearsal

Try explaining the entire run in ninety seconds. Start with the map path and end with the four printed lines. Then ask your voice partner to choose one question at a time.

1. When does the file open, and when does the first drone exist?
2. Which objects survive across both fleet trials? Which ones must be recreated?
3. Why does path A win the first search? What would change if path B were a priority hub?
4. Explain the two rejections on turn two of the shared trial without looking at the output.
5. Why does a restricted crossing need both a location and a pending destination?
6. What gets retried after a reservation fails? What happens if the spread trial still fails?
7. How do you know four turns is the best possible result here? Why can't you make the same claim about every map?

If you lose the thread, return to these three questions. **What does the map allow?** The parser and graph describe it. **Where could a drone go?** The route finder produces candidates. **When can everyone get there?** The planner compares simulations, and the winning movement lines tell the story turn by turn.

For deeper practice, use the [class guide](overview.md), [worked traces](docs/evaluation/worked-traces.md) and [examiner pack](docs/evaluation/README.md).
