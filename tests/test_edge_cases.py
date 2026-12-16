"""End-to-end parser, CLI, and simultaneous scheduling regressions."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fleet_planner import FleetPlanner
from graph import Graph
from main import main
from parse import InputFormatError, InputParser, MapDefinition
from routing_types import RoutesByDrone, Schedule
from schedule_validator import ScheduleValidator
from simulator import Simulator


BASE = """nb_drones: 1
start_hub: start 0 0
hub: middle 1 0
end_hub: end 2 0
connection: start-middle
connection: middle-end
"""


def parse_text(text: str) -> MapDefinition:
    """Parse a temporary UTF-8 map through the production parser."""

    with TemporaryDirectory() as directory:
        path = Path(directory) / "map.txt"
        path.write_text(text, encoding="utf-8")
        return InputParser(path).parse()


class ParserEdgeTests(unittest.TestCase):
    """Reject malformed records while retaining documented flexibility."""

    def test_invalid_records_report_line_and_cause(self) -> None:
        """Malformed values and relationships report their source line."""

        cases = [
            ("nb_drones: 1", "nb_drones: 0", "greater than zero"),
            ("nb_drones: 1", "nb_drones: -2", "greater than zero"),
            ("nb_drones: 1", "nb_drones: many", "integer"),
            ("middle 1 0", "middle x 0", "integer"),
            ("middle 1 0", "mid-dle 1 0", "names cannot"),
            ("middle 1 0", "middle 1 0 [zone=unknown]", "zone must"),
            ("middle 1 0", "middle 1 0 [max_drones=0]", "greater than"),
            ("middle 1 0", "middle 1 0 [max_drones=-1]", "greater than"),
            ("middle 1 0", "middle 1 0 [max_drones=x]", "integer"),
            ("middle 1 0", "middle 1 0 [color=red", "brackets"),
            ("middle 1 0", "middle 1 0 [color=red] extra", "after metadata"),
            ("middle 1 0", "middle 1 0 [color=red color=blue]", "duplicate"),
            ("middle 1 0", "middle 1 0 [color]", "key=value"),
            ("middle 1 0", "middle 1 0 [color=[red]]", "nested"),
            ("middle 1 0", "middle] 1 0 [color=red]", "brackets"),
            ("start-middle", "start-absent", "unknown"),
            ("start-middle", "start-middle [max_link_capacity=0]", "greater"),
            ("start-middle", "start-middle [max_link_capacity=x]", "integer"),
            ("hub: middle", "unknown: middle", "unknown record"),
        ]
        for old, new, cause in cases:
            with self.subTest(value=new):
                with self.assertRaisesRegex(InputFormatError,
                                            f"Line [0-9]+:.*{cause}"):
                    parse_text(BASE.replace(old, new))

    def test_missing_and_duplicate_required_records(self) -> None:
        """There must be exactly one count, start, and end record."""

        for prefix in ("nb_drones:", "start_hub:", "end_hub:"):
            record = next(line for line in BASE.splitlines()
                          if line.startswith(prefix))
            for text in (BASE.replace(record + "\n", ""),
                         BASE + record + "\n"):
                with self.subTest(prefix=prefix, text=text):
                    with self.assertRaises(InputFormatError):
                        parse_text(text)
        with self.assertRaisesRegex(InputFormatError, "Missing nb_drones"):
            parse_text("# empty map\n")

    def test_undirected_duplicates_and_forward_references(self) -> None:
        """Reversed duplicates and links preceding their hubs are invalid."""

        with self.assertRaisesRegex(InputFormatError, "duplicate connection"):
            parse_text(BASE + "connection: middle-start\n")
        with self.assertRaisesRegex(InputFormatError, "defined before"):
            parse_text(BASE.replace("hub: middle 1 0\n", "")
                       + "hub: middle 1 0\n")

    def test_comments_and_unlimited_endpoints(self) -> None:
        """Endpoint capacity metadata is ignored even when non-numeric."""

        result = parse_text(BASE.replace(
            "start 0 0", "start -2 -3 [max_drones=ignored]"
        ).replace("end 2 0", "end 2 0 [max_drones=-1]")
            .replace("middle 1 0", "middle 1 0 [color=custom]")
            .replace("nb_drones: 1", "# heading\n\nnb_drones: 1 # count"))
        self.assertEqual(result.start_hub.position.x, -2)
        self.assertIsNone(result.start_hub.metadata.max_drones)
        self.assertIsNone(result.end_hub.metadata.max_drones)
        self.assertEqual(result.hubs[0].metadata.color, "custom")


class CliEdgeTests(unittest.TestCase):
    """Errors use stderr and nonzero statuses without partial schedules."""

    def run_cli(self, arguments: list[str]) -> tuple[int, str, str]:
        """Capture a public CLI call without starting a subprocess."""

        output, errors = StringIO(), StringIO()
        with patch("sys.argv", ["main.py", *arguments]), \
                redirect_stdout(output), redirect_stderr(errors):
            status = main()
        return status, output.getvalue(), errors.getvalue()

    def test_usage_and_help(self) -> None:
        """Missing/extra arguments fail; help exits successfully."""

        for arguments in ([], ["a", "b"], ["--unknown"]):
            status, output, errors = self.run_cli(arguments)
            self.assertEqual((status, output), (2, ""))
            self.assertIn("usage:", errors)
        status, output, errors = self.run_cli(["--help"])
        self.assertEqual((status, errors), (0, ""))
        self.assertIn("--visualize", output)

    def test_file_format_and_unreachable_errors(self) -> None:
        """Missing files, invalid UTF-8, malformed maps, and no route fail."""

        with TemporaryDirectory() as directory:
            path = Path(directory) / "map.txt"
            cases = [None, b'\xff', b'nb_drones: 0\n',
                     BASE.replace("connection: middle-end\n", "").encode()]
            for content in cases:
                with self.subTest(content=content):
                    if content is not None:
                        path.write_bytes(content)
                    status, output, errors = self.run_cli([str(path)])
                    self.assertEqual((status, output), (1, ""))
                    self.assertTrue(errors.startswith("Error:"))
                    self.assertNotIn("Traceback", errors)


class SchedulingEdgeTests(unittest.TestCase):
    """Replay interacting routes independently after scheduling."""

    def test_conflicting_spread_falls_back_to_a_shared_route(self) -> None:
        """A capacity-one swap cannot deadlock the selected fleet plan."""

        text = """nb_drones: 2
start_hub: start 0 0
hub: a 1 0
hub: b 1 1
end_hub: end 2 0
connection: start-a
connection: start-b
connection: a-b
connection: a-end
connection: b-end
"""
        data = parse_text(text)
        graph = Graph(data)
        routes = [["start", "a", "b", "end"],
                  ["start", "b", "a", "end"]]
        with self.assertRaisesRegex(ValueError, "stuck"):
            Simulator(data, graph).traverse_routes(dict(enumerate(routes, 1)))
        lines = FleetPlanner(data, graph).choose_schedule(routes)
        ScheduleValidator(data).validate(lines)
        self.assertEqual(len(lines), 4)

    def schedule(
        self, text: str, routes: RoutesByDrone,
    ) -> Schedule:
        """Schedule assigned routes and independently replay their output."""

        data = parse_text(text)
        lines = Simulator(data, Graph(data)).traverse_routes(routes)
        ScheduleValidator(data).validate(lines)
        return lines

    def test_merging_routes_free_space_in_the_same_turn(self) -> None:
        """A later-ordered departure lets an earlier proposal enter its hub."""

        text = """nb_drones: 2
start_hub: start 0 0
hub: a 1 0
hub: b 2 0
hub: merge 3 0
hub: tail 4 0
end_hub: end 5 0
connection: start-a
connection: a-b
connection: b-merge
connection: start-merge
connection: merge-tail
connection: tail-end
"""
        lines = self.schedule(text, {
            1: ["start", "a", "b", "merge", "tail", "end"],
            2: ["start", "merge", "tail", "end"],
        })
        self.assertEqual(len(lines), 5)

    def test_opposing_moves_share_one_link_capacity(self) -> None:
        """A swap needs two link slots; capacity one uses sequential moves."""

        for capacity in (1, 2):
            text = f"""nb_drones: 2
start_hub: start 0 0
hub: a 1 0 [max_drones={2 if capacity == 1 else 1}]
hub: b 1 1 [max_drones={2 if capacity == 1 else 1}]
end_hub: end 2 0
connection: start-a
connection: start-b
connection: a-b [max_link_capacity={capacity}]
connection: a-end
connection: b-end
"""
            with self.subTest(capacity=capacity):
                lines = self.schedule(text, {
                    1: ["start", "a", "b", "end"],
                    2: ["start", "b", "a", "end"],
                })
                self.assertEqual(len(lines), 4 if capacity == 1 else 3)

    def test_competing_restricted_arrivals_reserve_destination(self) -> None:
        """Different incoming links cannot overbook a restricted hub."""

        text = """nb_drones: 2
start_hub: start 0 0
hub: a 1 0
hub: b 1 1
hub: restricted 2 0 [zone=restricted]
end_hub: end 3 0
connection: start-a
connection: start-b
connection: a-restricted
connection: b-restricted
connection: restricted-end
"""
        lines = self.schedule(text, {
            1: ["start", "a", "restricted", "end"],
            2: ["start", "b", "restricted", "end"],
        })
        self.assertEqual(len(lines), 5)
        self.assertEqual(lines[1], "D1-a-restricted")
        self.assertIn("D2-b-restricted", lines[2])

    def test_restricted_exit_slower_than_entry(self) -> None:
        """Retry safely if two arrivals need a single departure slot."""

        text = """nb_drones: 4
start_hub: start 0 0
hub: gate 1 0 [zone=restricted max_drones=2]
end_hub: end 2 0
connection: start-gate [max_link_capacity=2]
connection: gate-end
"""
        lines = self.schedule(text, {
            i: ["start", "gate", "end"] for i in range(1, 5)
        })
        self.assertEqual(lines[1], "D1-gate D2-gate")
