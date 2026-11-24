"""Tests for shortest-route discovery and reconstruction."""

from pathlib import Path
import unittest

from graph import Graph
from parse import (
    Connection,
    Hub,
    HubKind,
    HubMetadata,
    InputParser,
    MapDefinition,
    Position,
    ZoneKind,
)
from route_finder import RouteFinder


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LINEAR_MAP = PROJECT_ROOT / "maps" / "easy" / "01_linear_path.txt"
FORK_MAP = PROJECT_ROOT / "maps" / "easy" / "02_simple_fork.txt"


def make_hub(
    kind: HubKind,
    name: str,
    zone: ZoneKind = ZoneKind.NORMAL,
) -> Hub:
    """Create a hub with only the route-relevant metadata varied."""

    return Hub(
        kind=kind,
        name=name,
        position=Position(0, 0),
        metadata=HubMetadata(zone=zone),
    )


def make_map(
    hubs: tuple[Hub, ...],
    connections: tuple[Connection, ...],
    *,
    start_name: str = "start",
    end_name: str = "end",
) -> MapDefinition:
    """Create a one-drone map with named start and end hubs."""

    return MapDefinition(
        drone_count=1,
        start_hub=make_hub(HubKind.START, start_name),
        hubs=hubs,
        end_hub=make_hub(HubKind.END, end_name),
        connections=connections,
    )


class RouteFinderTests(unittest.TestCase):
    """Verify shortest-path search and start-to-end reconstruction."""

    def test_movement_cost_reflects_each_zone_kind(self) -> None:
        """Zone costs should be testable independently from graph search."""

        expected_costs = {
            ZoneKind.NORMAL: 1,
            ZoneKind.PRIORITY: 1,
            ZoneKind.RESTRICTED: 2,
            ZoneKind.BLOCKED: None,
        }

        for zone, expected in expected_costs.items():
            with self.subTest(zone=zone):
                self.assertEqual(
                    RouteFinder._movement_cost(zone),
                    expected,
                )

    def test_linear_route_is_returned_from_start_to_end(self) -> None:
        """The bundled linear map should produce a forward route."""

        map_data = InputParser(LINEAR_MAP).parse()

        route = RouteFinder(Graph(map_data)).find_shortest_path()

        self.assertEqual(
            route,
            ["start", "waypoint1", "waypoint2", "goal"],
        )

    def test_end_hub_does_not_need_to_be_named_goal(self) -> None:
        """Route reconstruction should use the parsed end-hub name."""

        map_data = make_map(
            (),
            (Connection("origin", "destination"),),
            start_name="origin",
            end_name="destination",
        )

        route = RouteFinder(Graph(map_data)).find_shortest_path()

        self.assertEqual(route, ["origin", "destination"])

    def test_disconnected_destination_returns_empty_route(self) -> None:
        """An unreachable end hub should be represented by an empty list."""

        route = RouteFinder(Graph(make_map((), ()))).find_shortest_path()

        self.assertEqual(route, [])

    def test_blocked_hub_is_not_used(self) -> None:
        """A path whose only intermediate hub is blocked is unreachable."""

        blocked = make_hub(HubKind.REGULAR, "blocked", ZoneKind.BLOCKED)
        map_data = make_map(
            (blocked,),
            (
                Connection("start", "blocked"),
                Connection("blocked", "end"),
            ),
        )

        route = RouteFinder(Graph(map_data)).find_shortest_path()

        self.assertEqual(route, [])

    def test_entering_restricted_hub_costs_two_turns(self) -> None:
        """Restricted-zone entry should add two to the shortest distance."""

        restricted = make_hub(
            HubKind.REGULAR,
            "restricted",
            ZoneKind.RESTRICTED,
        )
        map_data = make_map(
            (restricted,),
            (
                Connection("start", "restricted"),
                Connection("restricted", "end"),
            ),
        )
        finder = RouteFinder(Graph(map_data))

        route = finder.find_shortest_path()

        self.assertEqual(route, ["start", "restricted", "end"])
        self.assertEqual(finder.distances["restricted"], 2)
        self.assertEqual(finder.distances["end"], 3)

    def test_equal_cost_routes_are_selected_consistently(self) -> None:
        """Heap ordering should make repeated equal-cost searches stable."""

        alpha = make_hub(HubKind.REGULAR, "alpha")
        beta = make_hub(HubKind.REGULAR, "beta")
        map_data = make_map(
            (beta, alpha),
            (
                Connection("start", "beta"),
                Connection("beta", "end"),
                Connection("start", "alpha"),
                Connection("alpha", "end"),
            ),
        )

        routes = [
            RouteFinder(Graph(map_data)).find_shortest_path()
            for _ in range(3)
        ]

        self.assertEqual(
            routes,
            [["start", "alpha", "end"]] * 3,
        )

    def test_fork_candidates_find_both_branches(self) -> None:
        """Excluding a best-route link reveals the other fork branch."""

        graph = Graph(InputParser(FORK_MAP).parse())
        finder = RouteFinder(graph)

        self.assertEqual(
            finder.find_candidate_paths(),
            [
                ["start", "junction", "path_a", "goal"],
                ["start", "junction", "path_b", "goal"],
            ],
        )
        self.assertEqual(finder.distances["goal"], 3)

    def test_priority_preference_does_not_depend_on_names(self) -> None:
        """Either alphabetical branch wins when it has the priority hub."""

        for priority_name, normal_name in (("z", "a"), ("a", "z")):
            with self.subTest(priority=priority_name):
                map_data = make_map(
                    (
                        make_hub(HubKind.REGULAR, normal_name),
                        make_hub(HubKind.REGULAR, priority_name,
                                 ZoneKind.PRIORITY),
                    ),
                    (
                        Connection("start", normal_name),
                        Connection(normal_name, "end"),
                        Connection("start", priority_name),
                        Connection(priority_name, "end"),
                    ),
                )
                finder = RouteFinder(Graph(map_data))
                preferred = ["start", priority_name, "end"]
                self.assertEqual(finder.find_shortest_path(), preferred)
                self.assertEqual(finder.distances["end"], 2)
                self.assertEqual(finder.find_candidate_paths(), [
                    preferred, ["start", normal_name, "end"],
                ])
                self.assertEqual(finder.find_candidate_paths(1), [preferred])

    def test_priority_preference_survives_a_merge(self) -> None:
        """A shared normal tail retains the preferred branch's score."""

        map_data = make_map(
            (
                make_hub(HubKind.REGULAR, "a"),
                make_hub(HubKind.REGULAR, "z"),
                make_hub(HubKind.REGULAR, "priority", ZoneKind.PRIORITY),
                make_hub(HubKind.REGULAR, "normal"),
                make_hub(HubKind.REGULAR, "merge"),
            ),
            (
                Connection("start", "a"),
                Connection("a", "normal"),
                Connection("normal", "merge"),
                Connection("start", "z"),
                Connection("z", "priority"),
                Connection("priority", "merge"),
                Connection("merge", "end"),
            ),
        )
        finder = RouteFinder(Graph(map_data))
        self.assertEqual(finder.find_shortest_path(),
                         ["start", "z", "priority", "merge", "end"])
        self.assertEqual(finder.distances["end"], 4)

    def test_alternatives_prefer_priority_before_truncation(self) -> None:
        """A candidate limit keeps the preferred equal-cost alternative."""

        map_data = make_map(
            (make_hub(HubKind.REGULAR, "a"),)
            + tuple(make_hub(HubKind.REGULAR, name, ZoneKind.PRIORITY)
                    for name in ("p", "q", "r")),
            (
                Connection("start", "a"),
                Connection("start", "p"),
                Connection("a", "q"),
                Connection("p", "q"),
                Connection("p", "r"),
                Connection("q", "end"),
                Connection("r", "end"),
            ),
        )
        finder = RouteFinder(Graph(map_data))
        expected = [
            ["start", "p", "q", "end"],
            ["start", "p", "r", "end"],
            ["start", "a", "q", "end"],
        ]
        self.assertEqual(finder.find_candidate_paths(), expected)
        self.assertEqual(finder.find_candidate_paths(2), expected[:2])

    def test_more_priority_hubs_win_only_at_equal_cost(self) -> None:
        """Count priority entries along the whole route, keeping time first."""

        for shortcut in (False, True):
            with self.subTest(shortcut=shortcut):
                connections: tuple[Connection, ...] = (
                    Connection("start", "a_priority"),
                    Connection("a_priority", "normal"),
                    Connection("normal", "end"),
                    Connection("start", "z_priority"),
                    Connection("z_priority", "second_priority"),
                    Connection("second_priority", "end"),
                )
                if shortcut:
                    connections += (Connection("start", "normal"),)
                map_data = make_map(
                    tuple(make_hub(HubKind.REGULAR, name, ZoneKind.PRIORITY)
                          for name in ("a_priority", "z_priority",
                                       "second_priority"))
                    + (make_hub(HubKind.REGULAR, "normal"),),
                    connections,
                )
                finder = RouteFinder(Graph(map_data))
                expected = (["start", "normal", "end"] if shortcut else
                            ["start", "z_priority", "second_priority", "end"])
                self.assertEqual(finder.find_shortest_path(), expected)
                self.assertEqual(finder.distances["end"], 2 if shortcut else 3)

    def test_single_route_has_no_alternative_candidate(self) -> None:
        """A connection whose removal disconnects the map adds no route."""

        graph = Graph(InputParser(LINEAR_MAP).parse())

        self.assertEqual(
            RouteFinder(graph).find_candidate_paths(),
            [["start", "waypoint1", "waypoint2", "goal"]],
        )

    def test_excluding_connection_works_in_both_directions(self) -> None:
        """Connection exclusion uses the undirected endpoint pair."""

        graph = Graph(InputParser(FORK_MAP).parse())
        finder = RouteFinder(graph)

        self.assertEqual(
            finder.find_shortest_path(
                excluded_connection=frozenset(("path_a", "junction"))
            ),
            ["start", "junction", "path_b", "goal"],
        )

    def test_candidate_limit_must_be_positive(self) -> None:
        """A zero path limit cannot produce a useful candidate list."""

        graph = Graph(InputParser(FORK_MAP).parse())

        with self.assertRaisesRegex(ValueError, "must be positive"):
            RouteFinder(graph).find_candidate_paths(0)


if __name__ == "__main__":
    unittest.main()
