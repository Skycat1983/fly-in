"""Display a generated schedule as a colored terminal replay."""

import math
import os
import sys
import time
from typing import TextIO

from formatting import parse_movement
from parse import Hub, HubKind, MapDefinition
from routing_types import Schedule

# TerminalRenderer replays a schedule for display without making scheduling
# decisions.

COLORS = {
    "black": 30, "red": 31, "green": 32, "yellow": 33,
    "blue": 34, "magenta": 35, "purple": 35, "cyan": 36,
    "white": 37, "gray": 90, "grey": 90, "orange": 33,
    "brown": 33, "gold": 93, "lime": 92, "violet": 95,
    "crimson": 91, "darkred": 31, "maroon": 31,
}


class TerminalRenderer:
    """Replay movements for display without making scheduling decisions."""

    def __init__(
        self, map_data: MapDefinition, *, stream: TextIO | None = None,
    ) -> None:
        """Keep map labels and the output stream used by playback."""

        self.map_data = map_data
        self.stream = sys.stdout if stream is None else stream
        self.hubs = {hub.name: hub for hub in map_data.all_hubs}
        self.links = {
            f"{link.source}-{link.destination}": link
            for link in map_data.connections
        }

    @staticmethod
    def _text(value: str) -> str:
        """Keep map labels printable inside terminal frames."""

        return "".join(char if char.isprintable() else "?" for char in value)

    def _hub_label(self, hub: Hub, color: bool) -> str:
        """Color a hub name using a named or stable custom approximation."""

        label = self._text(hub.name)
        configured = hub.metadata.color
        code = COLORS.get((configured or "").lower())
        if configured and code is None:
            # The format allows arbitrary color names. Keep visual feedback
            # for custom names using a stable, readable ANSI approximation.
            code = (31, 32, 33, 34, 35, 36)[
                sum(configured.encode("utf-8")) % 6
            ]
        if color and code is not None:
            return f"\033[{code}m{label}\033[0m"
        return label

    def _frame(
        self, turn: int, total: int, positions: dict[int, str],
        pending: dict[int, str], moved: set[int], color: bool,
    ) -> str:
        """Describe hubs, waiting drones, restricted transit, and delivery."""

        end = self.map_data.end_hub.name
        delivered = sum(location == end for location in positions.values())
        lines = [
            f"Turn {turn} / {total} — "
            f"Delivered: {delivered} / {self.map_data.drone_count}",
            "",
        ]
        for hub in self.map_data.all_hubs:
            occupants = []
            for drone_id, location in positions.items():
                if location != hub.name:
                    continue
                status = ""
                if hub.kind is HubKind.END:
                    status = " (delivered)"
                elif turn > 0 and drone_id not in moved:
                    status = " (waiting)"
                occupants.append(f"D{drone_id}{status}")
            role = ""
            if hub.kind is HubKind.START:
                role = "start, "
            elif hub.kind is HubKind.END:
                role = "end, "
            lines.append(
                f"{self._hub_label(hub, color)} "
                f"[{role}{hub.metadata.zone.value}]  "
                + ("  ".join(occupants) if occupants else "—")
            )

        transit = [
            f"D{drone_id} on {self._text(positions[drone_id])} "
            f"→ {self._text(destination)}"
            for drone_id, destination in sorted(pending.items())
        ]
        lines.extend(["", "In transit: " + ("; ".join(transit) or "—")])
        return "\n".join(lines)

    def play(self, turn_lines: Schedule, delay: float = 0.3) -> None:
        """Show the initial state and each scheduled turn.

        Interactive terminals redraw in place. Redirected output and dumb
        terminals receive plain frames without delays or cursor controls.
        NO_COLOR disables colors while retaining interactive playback.
        Callers supply generated schedules; rule validation is separate.
        """

        if not math.isfinite(delay) or delay < 0:
            raise ValueError("delay must be a finite, non-negative number")
        interactive = self.stream.isatty() and os.environ.get("TERM") != "dumb"
        color = interactive and "NO_COLOR" not in os.environ
        positions = {
            drone_id: self.map_data.start_hub.name
            for drone_id in range(1, self.map_data.drone_count + 1)
        }
        pending: dict[int, str] = {}
        try:
            if interactive:
                self.stream.write("\033[?25l")
            for turn in range(len(turn_lines) + 1):
                moved: set[int] = set()
                if turn:
                    for token in turn_lines[turn - 1].split():
                        drone_id, target = parse_movement(
                            token, self.map_data.drone_count, turn,
                        )
                        if target in self.hubs:
                            pending.pop(drone_id, None)
                        else:
                            link = self.links.get(target)
                            if link is None:
                                raise ValueError(
                                    f"Unknown location {target!r}"
                                )
                            pending[drone_id] = (
                                link.destination
                                if positions[drone_id] == link.source
                                else link.source
                            )
                        positions[drone_id] = target
                        moved.add(drone_id)
                    if interactive and delay:
                        time.sleep(delay)
                if interactive:
                    self.stream.write("\033[2J\033[H")
                elif turn:
                    self.stream.write("\n")
                self.stream.write(self._frame(
                    turn, len(turn_lines), positions, pending, moved, color,
                ) + "\n")
                self.stream.flush()
        finally:
            if interactive:
                self.stream.write("\033[0m\033[?25h")
                self.stream.flush()
