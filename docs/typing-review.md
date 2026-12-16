# Fly-in v3.1 typing guide

The project uses `typing.TypeAlias` and `NamedTuple` to support Python 3.10.
Aliases describe existing types. In particular, mypy treats both `Route`
and `Schedule` as `list[str]`. Schedule replay checks the contents.

| Module | Type | Meaning |
| --- | --- | --- |
| routing_types | Route | Hub names in travel order, including both endpoints |
| routing_types | RoutesByDrone | Each drone ID mapped to its route |
| routing_types | Schedule | One formatted movement line per turn |
| route_finder | RouteScore | Travel time followed by negated priority visits |
| route_finder | QueueEntry | Same ordering as RouteScore, then hub name |
| parse.models | Location | A hub or a connection occupied during transit |
| parse.syntax | RawMetadata | Text keys and values before conversion |
| parse.validation | LocatedHub, LocatedConnection | Source line paired with a parsed object |
| schedule_validator | ReplayState | Drone positions and mandatory arrivals |

Dijkstra compares named tuples from left to right. Lower travel time wins.
For equal times, three priority visits score −3 and beat two visits at −2.
The heap uses the hub name to resolve any remaining tie.

The validator copies both dictionaries before replaying a turn. Every move
reads the original state and writes to the projected state. The dictionaries
can share frozen hub and connection objects. Replay remains independent of
the simulator.

Run `make lint`, `make lint-strict`, `make test` and `make benchmark` after
changing these types. Compare movement lines as well as turn counts when
changing queue ordering.
