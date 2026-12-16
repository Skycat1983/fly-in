"""Drone state and simultaneous movement scheduling."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from formatting import format_movement
from graph import Graph
from parse import Connection, Hub, Location, MapDefinition, ZoneKind
from routing_types import Route, RoutesByDrone, Schedule


class ScheduleConflict(ValueError):
    """Report a trial that cannot finish within the map capacities."""


@dataclass(frozen=True)
class MoveProposal:
    """Describe one possible move without changing drone state."""

    drone: Drone
    destination: Location
    connection: Connection
    next_route_index: int
    in_transit_to: Hub | None
    required: bool = False

    @property
    def target_hub(self) -> Hub:
        """Return the eventual hub even when this move enters transit."""

        if isinstance(self.destination, Hub):
            return self.destination
        if self.in_transit_to is None:
            raise ValueError("A transit move must target a hub")
        return self.in_transit_to

    @property
    def link_key(self) -> tuple[str, str]:
        """Use the stored endpoint order for both directions of travel."""

        return self.connection.source, self.connection.destination

    @property
    def output_name(self) -> str:
        """Return the hub or connection name printed for this move."""

        if isinstance(self.destination, Hub):
            return self.destination.name
        return f"{self.destination.source}-{self.destination.destination}"


class Drone:
    """Track one drone's position along a planned route."""

    def __init__(self, graph: Graph, drone_id: int) -> None:
        """Place a numbered drone at the map's start hub."""

        self.graph = graph
        self.drone_id: int = drone_id
        self.location: Location = graph.map_data.start_hub
        self.route_index: int = 0
        self.in_transit_to: Hub | None = None

    def get_id(self) -> int:
        """Return this drone's identifier."""

        return self.drone_id

    def propose_move(self, path: Route) -> MoveProposal | None:
        """Describe the next move, or None after delivery."""

        if not path:
            raise ValueError("A drone cannot move without a route")

        if self.in_transit_to is not None:
            if not isinstance(self.location, Connection):
                raise ValueError("A drone in transit must occupy a connection")
            return MoveProposal(
                self, self.in_transit_to, self.location,
                self.route_index + 1, None, required=True,
            )

        if self.route_index == len(path) - 1:
            return None

        next_index = self.route_index + 1
        destination = self.graph.get_hub(path[next_index])
        connection = self.graph.get_connection(
            path[self.route_index], destination.name
        )
        if destination.metadata.zone is ZoneKind.RESTRICTED:
            # Keep the route index at the source until next turn's arrival.
            return MoveProposal(
                self, connection, connection,
                self.route_index, destination,
            )

        return MoveProposal(
            self, destination, connection, next_index, None,
        )

    def apply_move(self, move: MoveProposal) -> None:
        """Apply a move that the simulator has accepted for this turn."""

        self.location = move.destination
        self.route_index = move.next_route_index
        self.in_transit_to = move.in_transit_to

    def move_one_turn(self, path: Route) -> str | None:
        """Advance this drone alone by one turn, returning its new location."""

        move = self.propose_move(path)
        if move is None:
            return None
        self.apply_move(move)
        return move.output_name


class Simulator:
    """Advance drones through routes one turn at a time."""

    def __init__(self, map_data: MapDefinition, graph: Graph) -> None:
        """Keep the map, graph, and count of completed turns."""

        self.map_data = map_data
        self.graph = graph
        self.turn_counter = 0

    def _find_conflicts(
        self, accepted: list[MoveProposal], drones: list[Drone],
        *, pipeline: bool,
    ) -> tuple[set[str], set[tuple[str, str]]]:
        """Return overloaded hubs and links for one proposed turn."""

        occupancy: Counter[str] = Counter()
        for drone in drones:
            if isinstance(drone.location, Hub):
                occupancy[drone.location.name] += 1
            if drone.in_transit_to is not None:
                occupancy[drone.in_transit_to.name] += 1

        link_use: Counter[tuple[str, str]] = Counter()
        reservations: Counter[str] = Counter()
        for move in accepted:
            target = move.target_hub
            if isinstance(move.drone.location, Hub):
                occupancy[move.drone.location.name] -= 1
            # Required arrivals replace a reservation already counted.
            if move.required:
                continue
            if pipeline and move.in_transit_to is not None:
                reservations[target.name] += 1
            else:
                occupancy[target.name] += 1
            link_use[move.link_key] += 1

        # Counter union takes the maximum per hub. The two counts
        # describe different turns, so adding them would double-book space.
        full_hubs = {
            name for name, count in (occupancy | reservations).items()
            if (capacity := self.graph.get_hub(name).metadata.max_drones)
            is not None and count > capacity
        }
        full_links = {
            key for key, count in link_use.items()
            if count > self.graph.get_connection(*key)
            .metadata.max_link_capacity
        }
        return full_hubs, full_links

    def _choose_moves(
        self, proposals: list[MoveProposal], drones: list[Drone],
        *, pipeline: bool,
    ) -> list[MoveProposal]:
        """Prune conflicting proposals using simultaneous projected counts.

        Begin with all moves so departures can free space even for swaps.
        Remove the lowest-priority conflicting optional move and recompute:
        removing a departure may consume space needed by another arrival.
        Required restricted arrivals are never removed. At most one move is
        removed per pass, so this terminates after at most len(proposals)
        removals. Selection is deterministic.
        """

        accepted = sorted(
            proposals,
            key=lambda move: (
                not move.required,
                -move.drone.route_index,
                move.drone.drone_id,
            ),
        )
        while accepted:
            full_hubs, full_links = self._find_conflicts(
                accepted, drones, pipeline=pipeline
            )
            if not full_hubs and not full_links:
                return accepted

            for index in range(len(accepted) - 1, -1, -1):
                move = accepted[index]
                if not move.required and (
                    move.link_key in full_links
                    or move.target_hub.name in full_hubs
                ):
                    del accepted[index]
                    break
            else:
                raise ScheduleConflict(
                    "Required arrivals exceed available capacity"
                )

        return []

    def traverse(self, path: Route) -> Schedule:
        """Assign one route to every drone and schedule their turns."""

        if not path:
            raise ValueError("No route reaches the end hub")

        routes_by_drone: RoutesByDrone = {
            drone_id: path
            for drone_id in range(1, self.map_data.drone_count + 1)
        }
        return self.traverse_routes(routes_by_drone)

    def traverse_routes(
        self, routes_by_drone: RoutesByDrone,
    ) -> Schedule:
        """Schedule drones using their assigned routes, one line per turn."""
        expected_ids = set(range(1, self.map_data.drone_count + 1))
        if set(routes_by_drone) != expected_ids:
            raise ValueError("Each drone needs exactly one assigned route")

        start_name = self.map_data.start_hub.name
        end_name = self.map_data.end_hub.name
        for route in routes_by_drone.values():
            if not route or route[0] != start_name or route[-1] != end_name:
                raise ValueError("Each route must run from start to end")
            for source, destination in zip(route, route[1:]):
                try:
                    self.graph.get_connection(source, destination)
                    hub = self.graph.get_hub(destination)
                except KeyError as error:
                    raise ValueError(
                        "A route contains an invalid step"
                    ) from error
                if hub.metadata.zone is ZoneKind.BLOCKED:
                    raise ValueError("A route cannot enter a blocked hub")

        try:
            return self._run(routes_by_drone, pipeline=True)
        except ScheduleConflict:
            # A downstream bottleneck may prevent a predicted departure.
            # Discard the trial and reserve space one turn earlier.
            return self._run(routes_by_drone, pipeline=False)

    def _run(
        self, routes_by_drone: RoutesByDrone, *, pipeline: bool,
    ) -> Schedule:
        """Simulate from scratch with overlapping or early reservations."""

        drones = [
            Drone(self.graph, drone_id)
            for drone_id in range(1, self.map_data.drone_count + 1)
        ]
        self.turn_counter = 0
        turn_lines: Schedule = []
        while True:
            # 1. Propose moves from the same turn-start state.
            proposals = [
                move for drone in drones
                if (
                    move := drone.propose_move(
                        routes_by_drone[drone.drone_id]
                    )
                ) is not None
            ]
            if not proposals:
                break

            # 2. Check capacity, including space reserved for transit arrival.
            accepted = self._choose_moves(
                proposals, drones, pipeline=pipeline
            )
            if not accepted:
                raise ScheduleConflict(
                    "No drone can move; the schedule is stuck"
                )

            # 3. Apply all accepted moves after the whole turn is decided.
            for move in accepted:
                move.drone.apply_move(move)

            # 4. Record one line with only the drones that moved.
            self.turn_counter += 1
            by_drone_id = sorted(
                accepted, key=lambda item: item.drone.drone_id
            )
            turn_lines.append(" ".join(
                format_movement(move.drone.get_id(), move.output_name)
                for move in by_drone_id
            ))

        return turn_lines
