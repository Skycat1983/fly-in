The project:

- turns a text map into typed data 
- plans routes and drone movements
- checks the resulting schedule
- displays it. 

The classes in the main project code divide those responsibilities:

### Map input

- `InputParser` ([parse/parser.py](/home/helaouta/fly_in/parse/parser.py)) reads a map file, coordinates parsing and validation, and returns a `MapDefinition`.
- `RecordParser` ([parse/records.py](/home/helaouta/fly_in/parse/records.py)) parses individual lines into typed records, such as a drone count, hub, or connection.
- `InputFormatError` ([parse/errors.py](/home/helaouta/fly_in/parse/errors.py)) represents errors in the map’s format.

### Map data

These immutable types live in [parse/models.py](/home/helaouta/fly_in/parse/models.py):

- `MapDefinition` holds the complete map: drone count, start and end hubs, regular hubs, and connections.
- `Hub` describes a named location, its coordinates, and metadata.
- `Connection` describes a link between two hubs.
- `HubMetadata` stores hub settings such as color, zone, and drone capacity.
- `ConnectionMetadata` stores link settings, including capacity.
- `Position` stores a hub’s coordinates; `DroneCount` holds the parsed drone count.
- `HubKind` distinguishes start, regular, and end hubs. `ZoneKind` identifies movement rules such as normal, blocked, restricted, or priority.

### Routing and movement

- `Graph` ([graph.py](/home/helaouta/fly_in/graph.py)) represents connections between hubs for route search.
- `RouteFinder` ([route_finder.py](/home/helaouta/fly_in/route_finder.py)) finds routes through the map.
- `FleetPlanner` ([fleet_planner.py](/home/helaouta/fly_in/fleet_planner.py)) plans routes for the drone fleet, accounting for shared map constraints.
- `Drone` ([simulator.py](/home/helaouta/fly_in/simulator.py)) tracks one drone’s state as it moves.
- `MoveProposal` ([simulator.py](/home/helaouta/fly_in/simulator.py)) is an immutable description of a proposed move.
- `Simulator` ([simulator.py](/home/helaouta/fly_in/simulator.py)) advances the drones through turns and produces the movement schedule.

### Checking and display

- `ScheduleValidator` ([schedule_validator.py](/home/helaouta/fly_in/schedule_validator.py)) replays a schedule against the map rules and raises an error if a move is invalid.
- `ScheduleValidationError` ([schedule_validator.py](/home/helaouta/fly_in/schedule_validator.py)) represents an invalid schedule.
- `TerminalRenderer` ([terminal_renderer.py](/home/helaouta/fly_in/terminal_renderer.py)) displays a schedule as a terminal replay; it handles presentation, not route or scheduling decisions.

The `*Tests` classes under `tests/` exercise these parts of the project. `TerminalStream` is a test helper that captures terminal output.