# Fly-in documentation

For evaluation readiness, start with the [sheet audit](evaluation/audit.md).
For a repo-aware voice quiz, use the [examiner pack](evaluation/README.md),
with tiered questions, answer criteria, session modes, and live-coding drills.

For a first-principles explanation, follow the
[learning guide](learning/README.md), with a build roadmap and separate concept
lessons, worked traces, exercises, and oral rehearsal.

Read [the execution walkthrough](../meta.md) to refresh how a run works.
Use the [talking points](talking-points.md) to explain and demonstrate the
benchmark, priority preference, and terminal renderer.
Start with [progress](progress/README.md) to see the current goal. Read the
[checkpoint log](progress/2026-10-29-restart.md) for the evidence and reasoning
behind the handoff. The checked-in [evaluation sheet](../fly-in-evaluation.md)
is available to remote readers. The original subject PDF is a local reference
and is not tracked in this repository; obtain it from the assignment if needed.
The code and tests show what is actually implemented, and the audit distinguishes
the older subject targets from the newer sheet's criteria.

## How to keep these notes useful

- Keep `progress/README.md` short: current goal, completed milestones, next
  milestones, and unresolved questions only.
- Add one dated checkpoint after a meaningful milestone or a problem worth
  remembering. Record the problem, decision, reason, evidence, and next step.
  Do not create a file for every work session.
- Update the progress board when a milestone changes. Put detailed reasoning
  in the checkpoint, not in the board.
- Use Git history for obsolete drafts. The removed notes remain available in
  earlier commits; they do not need to remain active documentation.
- The root [README](../README.md) contains setup, example input/output,
  algorithms, visualization, resources, and the AI-use disclosure.

## Project mental model

`main.py` handles the CLI. `InputParser` reads and validates a map; `Graph`
indexes its hubs and connections; `RouteFinder` can return a best route or a
small set of candidates; `FleetPlanner` compares a shared route with a spread
across those candidates; `simulator.py` schedules drones along the chosen
routes. A route is a *plan*, not a schedule.

`ScheduleValidator` independently replays generated movement lines in tests
to check adjacency, restricted transit, capacities, and delivery.
`TerminalRenderer` replays those lines for display when `--visualize` is used.
Both consumers use `formatting.parse_movement` to read tokens; the renderer
does not make scheduling decisions or validate capacity rules.

A hub is a graph vertex and a connection is a bidirectional edge. The current
route cost is the cost of **entering the destination hub**: normal and priority
cost 1 turn, restricted costs 2, and blocked cannot be entered. Coordinates
(including negative coordinates) describe placement; they are not edge weights.
This is why Dijkstra's algorithm is suitable: movement costs are nonnegative.

The start hub initially holds every drone and the end hub holds delivered
drones without capacity limits. Other hubs and connections have capacity limits.
Moves in one turn are simultaneous, so an outgoing drone frees hub space in
that turn. A restricted move occupies its connection in the first turn and
**must** arrive at the destination in the next turn. Waiting drones produce no
movement token.

For the one-route search, `previous[hub]` records the hub from which the best
known path arrived. Following those links from the end walks backward, so the
route is reversed once before returning it. `[]` currently means unreachable.
Priority zones cost 1 like normal zones. Among equal-cost routes, the finder
prefers the route entering more priority hubs. It compares
`(travel_cost, -priority_count)`; the negative count puts more priority visits
first without changing travel time. Candidate alternatives use the same order.

## Map guide

`make run` uses the supplied two-drone linear map. Use
`examples/one_drone_linear.txt` to revisit single-drone movement. The ten
supplied maps remain in `maps/`; the fork and capacity maps add competition.
Medium maps add dead ends, loops,
restricted zones, and priority choices. Hard maps combine these constraints.
The challenger map is optional.

| Map | Drone count | Subject target |
| --- | ---: | ---: |
| Easy: linear / fork / capacity | 2 / 4 / 4 | ≤6 / ≤8 / ≤6 turns |
| Medium: dead end / loop / priority | 5 / 6 / 5 | ≤12 / ≤15 / ≤12 turns |
| Hard: maze / capacity / ultimate | 8 / 12 / 15 | ≤30 / ≤35 / ≤45 turns |
| Challenger: impossible dream | 25 | 45-turn reference; optional |

These are the older subject optimization targets. For the supplied evaluation
sheet's different optima and margins, read the [audit](evaluation/audit.md).
Correct movement and capacity handling comes
first. Evaluation may use maps not included in this repository.

Run `make benchmark` to generate and independently replay all ten schedules,
then print their turn counts beside these targets. The command exits with
code 1 for an invalid schedule, an input error, or a missed required-map
target. The challenger is validated, but its 45-turn reference is informational.
`make test` checks behavior; `make benchmark` checks the supplied-map targets.
See the [validated baseline](progress/2026-11-16-benchmarks-priority.md).

## Terminal visualization

The default CLI still prints only movement lines. To watch a hub-list replay:

```sh
make visualize MAP=maps/easy/02_simple_fork.txt
python3 main.py maps/medium/03_priority_puzzle.txt --visualize --delay 0.5
```

Playback shows turn zero and every scheduled turn, including drone positions,
waiting drones, delivery counts, and restricted transit with its destination.
Hub labels use their configured colors; zone types remain visible as text.
Common color names map to ANSI terminal colors, with approximations for names
such as orange and brown. Custom color names receive a stable ANSI approximation.

`--delay` sets seconds between frames (default 0.3; zero plays immediately).
It must be finite and non-negative and affects only visualization. Interactive
terminals redraw in place. Ctrl-C stops playback and restores the cursor.
Set `NO_COLOR=1` to disable color. Redirected output and `TERM=dumb` produce
plain frames without animation delays or cursor controls.

This first renderer lists hubs in map order; it does not draw a coordinate-based
network. Large maps may require a taller terminal or redirected output to read
all rows. No extra packages are needed. See `python3 main.py --help` for options.
