#!/usr/bin/env python3
"""Command-line entry point for the drone routing program."""

import argparse
import math
from pathlib import Path
import sys

from fleet_planner import FleetPlanner
from graph import Graph
from parse import InputFormatError, InputParser
from route_finder import RouteFinder
from terminal_renderer import TerminalRenderer


def main() -> int:
    """Parse a map and print movements or replay a terminal visualization."""

    # ? doc?
    parser = argparse.ArgumentParser(description=__doc__)
    # ? metavar?
    parser.add_argument("map", type=Path, metavar="PATH_TO_MAP_FILE")
#  ? args?
    parser.add_argument("--visualize", action="store_true",
                        help="replay drone positions in the terminal")
    # ? args
    parser.add_argument("--delay", type=float, default=0.3, metavar="SECONDS",
                        help="seconds between visual frames (default: 0.3)")
    try:
        args = parser.parse_args()
        # ? explain
        if not math.isfinite(args.delay) or args.delay < 0:
            parser.error("--delay must be a finite, non-negative number")
    except SystemExit as error:
        return int(error.code or 0)

# the args supplied
    path = args.map

    try:
        # 
        map_data = InputParser(path).parse()
    except (OSError, UnicodeError, InputFormatError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    graph = Graph(map_data)
    # discover danidate routes
    route_finder = RouteFinder(graph)

    try:
        # how to distribute drones 
        candidates = route_finder.find_candidate_paths()
        turn_lines = FleetPlanner(map_data, graph).choose_schedule(candidates)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if args.visualize:
        try:
            TerminalRenderer(map_data).play(turn_lines, delay=args.delay)
        except KeyboardInterrupt:
            return 130
        except ValueError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    else:
        for line in turn_lines:
            print(line)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
