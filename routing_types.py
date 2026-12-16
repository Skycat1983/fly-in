"""Shared names for route assignments and formatted simulation output."""

from typing import TypeAlias

Route: TypeAlias = list[str]  # Hub names from start through end.
RoutesByDrone: TypeAlias = dict[int, Route]
Schedule: TypeAlias = list[str]  # One movement line per turn.
