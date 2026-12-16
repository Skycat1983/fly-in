# Fly-in class guide

Follow [the execution walkthrough](meta.md) for a single run or use the
[talking points](docs/talking-points.md) to rehearse. The CLI parses a map,
plans a schedule and prints or animates it. Tests and benchmarks also replay
the schedule independently.

### Map input

- `InputParser` ([parse/parser.py](parse/parser.py)) reads a map file, coordinates parsing and validation, and returns a `MapDefinition`.
- `RecordParser` ([parse/records.py](parse/records.py)) parses individual lines into typed records, such as a drone count, hub, or connection.
- `InputFormatError` ([parse/errors.py](parse/errors.py)) represents errors in the map’s format.

### Map data

These enums and frozen dataclasses live in [parse/models.py](parse/models.py):

- `MapDefinition` holds the complete map: drone count, start and end hubs, regular hubs, and connections.
- `Hub` describes a named location, its coordinates, and metadata.
- `Connection` describes a link between two hubs.
- `HubMetadata` stores hub settings such as color, zone, and drone capacity.
- `ConnectionMetadata` stores link settings, including capacity.
- `Position` stores a hub’s coordinates; `DroneCount` holds the parsed drone count.
- `HubKind` distinguishes start, regular, and end hubs. `ZoneKind` identifies movement rules such as normal, blocked, restricted, or priority.

### Routing and movement

- `Graph` ([graph.py](graph.py)) represents connections between hubs for route search.
- `RouteScore` ranks paths by cost and priority. `QueueEntry` adds a hub name to break heap ties.
- `RouteFinder` ([route_finder.py](route_finder.py)) finds routes through the map.
- `FleetPlanner` ([fleet_planner.py](fleet_planner.py)) plans routes for the drone fleet, accounting for shared map constraints.
- `Drone` ([simulator.py](simulator.py)) tracks one drone’s state as it moves.
- `MoveProposal` ([simulator.py](simulator.py)) is an immutable description of a proposed move.
- `ScheduleConflict` signals that a trial cannot finish under the capacity rules.
- `Simulator` ([simulator.py](simulator.py)) advances the drones through turns and produces the movement schedule.

### Checking and display

- `ReplayState` holds positions and pending arrivals for one turn.
- `ScheduleValidator` ([schedule_validator.py](schedule_validator.py)) replays a schedule against the map rules and raises an error if a move is invalid.
- `ScheduleValidationError` ([schedule_validator.py](schedule_validator.py)) represents an invalid schedule.
- `TerminalRenderer` ([terminal_renderer.py](terminal_renderer.py)) displays a schedule as a terminal replay; it handles presentation, not route or scheduling decisions.

The `*Tests` classes under `tests/` exercise these parts of the project. `TerminalStream` is a test helper that captures terminal output.
