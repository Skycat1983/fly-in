# Discover candidate routes and assign a fleet

Prerequisite: [scheduling](09-scheduling.md).

The shortest route for one drone may be a bottleneck for many. If every drone
queues behind a capacity-one link, another route can improve completion time
even if it is slightly longer. Path cost and fleet throughput are related but
different objectives.

## First prove manually assigned routes work

The simple fork has a shared start-to-junction link of capacity two, a junction
of capacity two, then two capacity-one branches. Give D1 and D3 path A, and D2
and D4 path B. The expected schedule is:

```text
D1-junction D2-junction
D1-path_a D2-path_b D3-junction D4-junction
D1-goal D2-goal D3-path_a D4-path_b
D3-goal D4-goal
```

All four drones finish in four turns. Using only one branch takes six with the
current scheduler. Manual assignment isolates the benefit of distribution
before adding route-discovery logic.

## How the current finder gets alternatives

1. Find the best route once.
2. Pair consecutive names with `zip(best, best[1:])`.
3. For each pair, create a fresh finder that excludes that undirected link.
4. Keep a discovered route if it differs from the best.
5. Use tuple route keys to deduplicate identical discoveries.
6. Sort alternatives by cost and priority preference, then return at most
   `max_paths` routes including the best.

Exclusion is a search parameter. The graph is not mutated, so later searches
and the simulator still see the original network.

This technique finds alternatives forced by removing one best-route link.
It does not enumerate every possible route. Several exclusions may produce
the same alternative. A useful route requiring a different combination of
choices may never be returned.

## What max_paths actually limits

`max_paths=3` caps the **returned candidate list**. It does not stop the current
loop after three searches. A best route with L links can still trigger L
alternative searches. If the limit is one, the function returns only the best
route without seeking alternatives. Values below one are rejected.

Keeping few candidates makes the next stage manageable, but can omit useful
paths. Raising the cap alone does not improve the discovery method itself.

## The two fleet trials

`FleetPlanner.choose_schedule` simulates:

- Shared: every drone uses candidate zero.
- Spread: candidates are assigned cyclically by drone ID.

The expression is:

```python
candidate_index = (drone_id - 1) % len(candidates)
```

With two candidates, IDs 1, 2, 3, 4 get indices 0, 1, 0, 1. Subtracting one
converts the one-based drone IDs to zero-based indexing. `%` gives the remainder
and wraps the assignment back to the first candidate.

Each trial uses a new Simulator, so it starts with fresh drone state. The
planner chooses the shorter valid output list. A tie favors shared. A failed
spread trial returns the shared result. It does not search all route-count
allocations or guarantee that round-robin matches the capacities of each path.

## Bottlenecks and overlapping routes

Two different route lists may share most of their links. Splitting drones
between them does not double the capacity of the shared section. It may simply
move the queue elsewhere. This is why evaluating the full simulation is more
informative than adding up individual route costs.

A future improvement could distribute more drones to a wider route or explore
different candidate subsets. Such an improvement should compare independently
validated completion times, not assume that “more routes” always means faster.

## Read the code and say it aloud

Read `find_candidate_paths` in [route_finder.py](../../route_finder.py) and
[fleet_planner.py](../../fleet_planner.py).

- “A candidate is a possible plan, not a reserved lane.”
- “Round-robin is a simple baseline; simulated completion time chooses the winner.”
- “The candidate cap limits returned choices, not every internal search.”

## Try it

With three candidates, which candidate does D8 receive? Can two different
candidates still compete for a capacity-one link?

**Check your answer:** `(8 - 1) % 3 = 1`, the second candidate. Yes: candidates
can overlap. The simulator, not the route list, enforces shared capacity.

Next: [priority preference](11-priority.md).
