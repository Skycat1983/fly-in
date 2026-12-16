"""Independent replay checks for printed drone schedules."""

from pathlib import Path
import unittest

from fleet_planner import FleetPlanner
from graph import Graph
from parse import InputParser
from route_finder import RouteFinder
from schedule_validator import ScheduleValidationError, ScheduleValidator


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class ScheduleValidatorTests(unittest.TestCase):
    """Check that valid output passes and specific rule breaks are detected."""

    def test_every_supplied_map_schedule_is_valid(self) -> None:
        """Replay all ten bundled map schedules against their input rules."""

        for path in sorted((PROJECT_ROOT / "maps").glob("*/*.txt")):
            if path.parent.name == "broken":
                continue
            with self.subTest(map=path.name):
                map_data = InputParser(path).parse()
                graph = Graph(map_data)
                candidates = RouteFinder(graph).find_candidate_paths()
                lines = FleetPlanner(map_data, graph).choose_schedule(
                    candidates
                )
                ScheduleValidator(map_data).validate(lines)

    def test_hub_overflow_is_rejected(self) -> None:
        """A high-capacity link cannot overfill its destination hub."""

        path = PROJECT_ROOT / "maps" / "easy" / "03_basic_capacity.txt"
        validator = ScheduleValidator(InputParser(path).parse())

        with self.assertRaisesRegex(ScheduleValidationError, "hub bottleneck"):
            validator.validate([
                "D1-bottleneck D2-bottleneck D3-bottleneck"
            ])

    def test_link_overflow_is_rejected(self) -> None:
        """Three drones cannot use a connection with capacity two."""

        path = PROJECT_ROOT / "tests" / "fixtures" / "wide_route.txt"
        validator = ScheduleValidator(InputParser(path).parse())

        with self.assertRaisesRegex(ScheduleValidationError, "connection"):
            validator.validate(["D1-lane D2-lane D3-lane"])

    def test_restricted_drone_must_arrive_next_turn(self) -> None:
        """An in-flight drone cannot wait on its connection."""

        path = PROJECT_ROOT / "examples" / "one_drone_restricted.txt"
        validator = ScheduleValidator(InputParser(path).parse())

        with self.assertRaisesRegex(ScheduleValidationError, "waited"):
            validator.validate(["D1-start-restricted", "", "D1-restricted"])

    def test_restricted_transit_cannot_be_skipped(self) -> None:
        """Direct arrival at a restricted hub violates the two-turn rule."""

        path = PROJECT_ROOT / "examples" / "one_drone_restricted.txt"
        validator = ScheduleValidator(InputParser(path).parse())

        with self.assertRaisesRegex(ScheduleValidationError, "skipped"):
            validator.validate(["D1-restricted"])

    def test_schedule_must_deliver_every_drone(self) -> None:
        """A partial output is not a completed simulation."""

        path = PROJECT_ROOT / "examples" / "one_drone_linear.txt"
        validator = ScheduleValidator(InputParser(path).parse())

        with self.assertRaisesRegex(ScheduleValidationError, "Not every"):
            validator.validate(["D1-waypoint1"])


if __name__ == "__main__":
    unittest.main()
