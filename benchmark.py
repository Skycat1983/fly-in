"""Replay supplied-map schedules and check documented completion targets."""

from pathlib import Path

from fleet_planner import FleetPlanner
from graph import Graph
from parse import InputFormatError, InputParser
from route_finder import RouteFinder
from schedule_validator import ScheduleValidator


PROJECT_ROOT = Path(__file__).resolve().parent
REQUIRED_TARGETS = {
    "easy/01_linear_path.txt": 6,
    "easy/02_simple_fork.txt": 8,
    "easy/03_basic_capacity.txt": 6,
    "medium/01_dead_end_trap.txt": 12,
    "medium/02_circular_loop.txt": 15,
    "medium/03_priority_puzzle.txt": 12,
    "hard/01_maze_nightmare.txt": 30,
    "hard/02_capacity_hell.txt": 35,
    "hard/03_ultimate_challenge.txt": 45,
}
OPTIONAL_REFERENCES = {"challenger/01_the_impossible_dream.txt": 45}


def main() -> int:
    """Fail on invalid schedules or missed required targets.

    The optional challenger is replayed too, but exceeding its reference
    turn count does not fail the command. Paths are relative to this script,
    so running from another directory produces the same results.
    """

    failed = False
    print(f"{'Map':<42} {'Turns':>5} {'Target':>6}  Result")
    for name, target in (REQUIRED_TARGETS | OPTIONAL_REFERENCES).items():
        optional = name in OPTIONAL_REFERENCES
        try:
            map_data = InputParser(PROJECT_ROOT / "maps" / name).parse()
            graph = Graph(map_data)
            candidates = RouteFinder(graph).find_candidate_paths()
            lines = FleetPlanner(map_data, graph).choose_schedule(candidates)
            ScheduleValidator(map_data).validate(lines)
        except (OSError, UnicodeError, InputFormatError, ValueError) as error:
            print(f"{name:<42} {'-':>5} {target:>6}  FAIL: {error}")
            failed = True
            continue

        turns = len(lines)
        if optional:
            result = "VALID (optional reference)"
        elif turns <= target:
            result = "PASS"
        else:
            result = "FAIL (over target)"
            failed = True
        print(f"{name:<42} {turns:>5} {target:>6}  {result}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
