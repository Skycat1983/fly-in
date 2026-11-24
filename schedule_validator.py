"""Replay movement lines against map rules without using the simulator."""

from collections import Counter

from formatting import parse_movement

from parse import Connection, Hub, HubKind, MapDefinition, ZoneKind


class ScheduleValidationError(ValueError):
    """Report a movement line that violates the map or turn rules."""


class ScheduleValidator:
    """Reconstruct drone positions from output and check each turn."""

    def __init__(self, map_data: MapDefinition) -> None:
        """Build independent hub and connection lookups from a parsed map."""

        self.map_data = map_data
        self.hubs = {hub.name: hub for hub in map_data.all_hubs}
        self.connections = {
            frozenset((link.source, link.destination)): link
            for link in map_data.connections
        }
        self.links_by_label = {
            f"{link.source}-{link.destination}": link
            for link in map_data.connections
        }

    def _parse_token(self, token: str, turn: int) -> tuple[int, str]:
        """Return the drone ID and named destination from one output token."""

        try:
            return parse_movement(token, self.map_data.drone_count, turn)
        except ValueError as error:
            raise ScheduleValidationError(str(error)) from error

    def _connection_between(
        self, source: str, destination: str, turn: int,
    ) -> Connection:
        """Return an adjacent link or report an illegal move."""

        link = self.connections.get(frozenset((source, destination)))
        if link is None:
            raise ScheduleValidationError(
                f"Turn {turn}: no connection from {source} to {destination}"
            )
        return link

    def _replay_move(
        self,
        drone_id: int,
        target: str,
        turn: int,
        positions: dict[int, Hub | Connection],
        pending: dict[int, Hub],
        next_positions: dict[int, Hub | Connection],
        next_pending: dict[int, Hub],
    ) -> Connection:
        """Record one output move and return the connection it uses."""

        current = positions[drone_id]
        if drone_id in pending:
            pending_destination = pending[drone_id]
            if (
                target != pending_destination.name
                or not isinstance(current, Connection)
            ):
                raise ScheduleValidationError(
                    f"Turn {turn}: D{drone_id} must arrive at "
                    f"{pending_destination.name}"
                )
            next_positions[drone_id] = pending_destination
            del next_pending[drone_id]
            return current

        if not isinstance(current, Hub) or current.kind is HubKind.END:
            raise ScheduleValidationError(
                f"Turn {turn}: D{drone_id} cannot move after delivery"
            )

        destination = self.hubs.get(target)
        if destination is not None:
            link = self._connection_between(current.name, target, turn)
            if destination.metadata.zone is ZoneKind.BLOCKED:
                raise ScheduleValidationError(
                    f"Turn {turn}: D{drone_id} entered a blocked hub"
                )
            if destination.metadata.zone is ZoneKind.RESTRICTED:
                raise ScheduleValidationError(
                    f"Turn {turn}: D{drone_id} skipped restricted transit"
                )
            next_positions[drone_id] = destination
            return link

        transit_link = self.links_by_label.get(target)
        if (
            transit_link is None
            or current.name not in (
                transit_link.source, transit_link.destination
            )
        ):
            raise ScheduleValidationError(
                f"Turn {turn}: D{drone_id} entered an unknown connection"
            )
        other_name = (
            transit_link.destination
            if current.name == transit_link.source
            else transit_link.source
        )
        destination = self.hubs[other_name]
        if destination.metadata.zone is not ZoneKind.RESTRICTED:
            raise ScheduleValidationError(
                f"Turn {turn}: D{drone_id} used transit for a normal hub"
            )
        next_positions[drone_id] = transit_link
        next_pending[drone_id] = destination
        return transit_link

    def validate(self, turn_lines: list[str]) -> None:
        """Raise on an invalid turn; return when every drone is delivered."""

        positions: dict[int, Hub | Connection] = {
            drone_id: self.map_data.start_hub
            for drone_id in range(1, self.map_data.drone_count + 1)
        }
        pending: dict[int, Hub] = {}

        for turn, line in enumerate(turn_lines, start=1):
            if all(
                position == self.map_data.end_hub
                for position in positions.values()
            ):
                raise ScheduleValidationError(
                    f"Turn {turn}: output continues after delivery"
                )

            next_positions = positions.copy()
            next_pending = pending.copy()
            seen: set[int] = set()
            link_use: Counter[tuple[str, str]] = Counter()

            for token in line.split():
                drone_id, target = self._parse_token(token, turn)
                if drone_id in seen:
                    raise ScheduleValidationError(
                        f"Turn {turn}: D{drone_id} moves twice"
                    )
                seen.add(drone_id)
                link = self._replay_move(
                    drone_id, target, turn, positions, pending,
                    next_positions, next_pending,
                )
                key = (link.source, link.destination)
                link_use[key] += 1
                if link_use[key] > link.metadata.max_link_capacity:
                    raise ScheduleValidationError(
                        f"Turn {turn}: connection "
                        f"{link.source}-{link.destination} "
                        "exceeds capacity"
                    )

            for drone_id in pending:
                if drone_id not in seen:
                    raise ScheduleValidationError(
                        f"Turn {turn}: D{drone_id} waited in transit"
                    )

            hub_use = Counter(
                location.name
                for location in next_positions.values()
                if isinstance(location, Hub)
            )
            for hub in self.hubs.values():
                capacity = hub.metadata.max_drones
                if hub.kind is HubKind.REGULAR and capacity is not None:
                    if hub_use[hub.name] > capacity:
                        raise ScheduleValidationError(
                            f"Turn {turn}: hub {hub.name} exceeds capacity"
                        )

            future_arrivals = Counter(
                hub.name for hub in next_pending.values()
            )
            for hub in self.hubs.values():
                capacity = hub.metadata.max_drones
                if hub.kind is HubKind.REGULAR and capacity is not None:
                    if future_arrivals[hub.name] > capacity:
                        raise ScheduleValidationError(
                            f"Turn {turn}: too many pending arrivals "
                            f"for {hub.name}"
                        )

            positions = next_positions
            pending = next_pending

        if any(
            position != self.map_data.end_hub
            for position in positions.values()
        ):
            raise ScheduleValidationError(
                "Not every drone reached the end hub"
            )
