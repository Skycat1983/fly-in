"""Find routes by travel time, preferring priority zones on cost ties."""

import heapq
from typing import NamedTuple

from graph import Graph
from parse import ZoneKind
from routing_types import Route


class RouteScore(NamedTuple):
    """Prefer shorter travel time, then more priority visits."""

    distance: int | float
    negative_priority: int


class QueueEntry(NamedTuple):
    """Order the heap by route score, breaking ties by hub name."""

    distance: int | float
    negative_priority: int
    hub_name: str


# RouteFinder finds least-cost routes and prefers priority zones
# when costs tie.


class RouteFinder:
    """Find least-cost routes through a parsed drone-zone graph."""

    def __init__(self, graph: Graph) -> None:
        """Store the graph and create empty search-state containers."""

        self.graph = graph
        # ? why this shape?
        self.distances: dict[str, int | float] = {}
        # ? why this shape?
        self.priority_counts: dict[str, int] = {}
        # ? why this shape?
        self.previous: dict[str, str | None] = {}
        self.visited: set[str] = set()

    def _initialize_search(self) -> list[QueueEntry]:
        """Reset the state needed at the beginning of Dijkstra's algorithm."""

    # Set every hub's distance to infinity
    # Set every hub's previous hub to None
    # Set every hub's priority count to zero

    # Create an empty visited set
    # Create an empty priority queue

    # Set the starting hub's distance to zero
    # Add the starting hub to the queue

        start_name = self.graph.map_data.start_hub.name

        self.distances = {
            # ! so every new path is less than infinity
            name: float("inf")
            for name in self.graph.hubs_by_name
        }
        self.distances[start_name] = 0
        self.priority_counts = {name: 0 for name in self.graph.hubs_by_name}

        self.previous = {
            name: None
            for name in self.graph.hubs_by_name
        }
        self.visited = set()

        priority_queue: list[QueueEntry] = []
        # ? what are the values here in 2nd arg? it's a tuple of what?
        heapq.heappush(priority_queue, QueueEntry(0, 0, start_name))
        return priority_queue

    @staticmethod
    def _movement_cost(zone: ZoneKind) -> int | None:
        """Return the entry cost, or ``None`` when the zone is blocked."""

        if zone is ZoneKind.BLOCKED:
            return None
        if zone is ZoneKind.RESTRICTED:
            return 2
        return 1

    def find_shortest_path(
        # every param after * must be named when called.
        self, *, excluded_connection: frozenset[str] | None = None,
    ) -> Route:
        """Return the least-cost route from the start hub to the end hub.

        An optional undirected connection can be excluded from this search.
        Equal-cost routes prefer more priority-hub entries. Hub names make
        otherwise equal queue entries deterministic.

        Returns:
            Hub names in travel order, including both endpoints. Returns an
            empty list when no route can reach the end hub.
        """

        priority_queue = self._initialize_search()
        start_name = self.graph.map_data.start_hub.name
        end_name = self.graph.map_data.end_hub.name

    # WHILE the priority queue is not empty:
        # Remove the cheapest entry from the queue
        # IF this hub has already been visited:
        #     Skip it
        # Mark this hub as visited
        # IF this is the destination:
        #     Stop searching
        # FOR each neighbour of this hub:
        #     IF the connection is excluded:
        #         Skip it
        #     IF the neighbour is blocked:
        #         Skip it
        #     Calculate the cost of entering the neighbour
        #     Add that cost to our current distance
        #     Calculate the new priority count
        #     IF this route is better than the previously
        #     recorded route to the neighbour:
        #         Update its distance
        #         Update its priority count
        #         Record the current hub as its predecessor
        #         Add the neighbour to the priority queue

        while len(priority_queue) > 0:
            entry = heapq.heappop(priority_queue)
            name = entry.hub_name
            # because the same name can be in the heap twice
            if name not in self.visited:
                self.visited.add(name)
                if name == end_name:
                    break

                for neighbour in self.graph.get_neighbours(name):
                    # immutable set. no add or remove
                    connection = frozenset((name, neighbour.name))
                    if connection == excluded_connection:
                        continue
                    step_cost = self._movement_cost(
                        neighbour.metadata.zone
                    )
                    if step_cost is None:
                        continue

                    new_distance = entry.distance + step_cost
                    priority_count = -entry.negative_priority + int(
                        neighbour.metadata.zone is ZoneKind.PRIORITY
                    )
                    # Tuples compare left to right: time first, then priority.
                    # Negation makes more priority visits sort earlier.
                    new_score = RouteScore(new_distance, -priority_count)
                    existing_score = RouteScore(
                        self.distances[neighbour.name],
                        -self.priority_counts[neighbour.name],
                    )
                    if new_score < existing_score:
                        self.distances[neighbour.name] = new_distance
                        self.priority_counts[neighbour.name] = priority_count
                        self.previous[neighbour.name] = name
                        heapq.heappush(priority_queue, QueueEntry(
                            new_distance, -priority_count, neighbour.name,
                        ))
        if self.distances[end_name] == float("inf"):
            return []

        route: Route = []
        current = end_name
        while current != start_name:
            route.append(current)
            predecessor = self.previous[current]
            if predecessor is None:
                return []
            current = predecessor

        route.append(start_name)
        route.reverse()
        return route

    #  max_paths caps the returned list, including best_route
    def find_candidate_paths(self, max_paths: int = 3) -> list[Route]:
        """Find the best route and alternatives avoiding one of its links.

        This bounded search does not enumerate every possible route. Each
        alternative comes from a new Dijkstra search with one connection of
        the best route excluded.
        """

        if max_paths < 1:
            raise ValueError("max_paths must be positive")

        best = self.find_shortest_path()
        if not best or max_paths == 1:
            return [best] if best else []

        end_name = self.graph.map_data.end_hub.name
        # '...' = any number of strings in the tuple
        alternatives: dict[tuple[str, ...], RouteScore] = {}
        for first, second in zip(best, best[1:]):
            # best     = ["start", "junction", "path_a", "goal"]
            # best[1:] = [         "junction", "path_a", "goal"]
            # zip produces adjacent pairs: (start, junction), then
            # (junction, path_a), then (path_a, goal).

            finder = RouteFinder(self.graph)
            excluded = frozenset((first, second))
            route = finder.find_shortest_path(
                excluded_connection=excluded
            )
            if route and route != best:
                alternatives[tuple(route)] = RouteScore(
                    finder.distances[end_name],
                    -finder.priority_counts[end_name],
                )

        ordered = sorted(
            alternatives,
            key=lambda route: (alternatives[route], route),
        )
        return [best, *[list(route) for route in ordered[:max_paths - 1]]]
