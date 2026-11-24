# Find one route with Dijkstra and a heap

Prerequisite: [graphs](05-graphs.md).

Dijkstra's algorithm finds a least-cost path when edge weights are nonnegative.
In this project, legal movements cost one or two turns. Breadth-first search
counts edges, so it is sufficient only when all relevant movements have the
same cost. A path with fewer edges can still take more turns.

Start by understanding travel cost alone. The current implementation adds a
secondary priority score, explained in [lesson 11](11-priority.md).

## The four search structures

| Structure | Question it answers |
| --- | --- |
| `distances[name]` | What is the cheapest cost discovered so far? |
| `previous[name]` | Which predecessor produced that route? |
| `visited` | Which hubs have been settled? |
| Heap queue | Which discovered state should be explored next? |

Initialize every distance to infinity except start, which is zero. Infinity
means no route has yet established a finite cost. Put start in the heap.

## Relaxation means improving a known route

When exploring a hub with cost `distance`, consider each legal neighbor:

```python
# Teaching version using only travel cost.
new_distance = distance + cost_of_entering_neighbor
if new_distance < distances[neighbor]:
    distances[neighbor] = new_distance
    previous[neighbor] = current
    # Queue the improved state for later exploration.
```

This comparison is called relaxation. It does not move a drone. It improves a
record about a possible route.

## A worked trace

Use three connections: `start-a`, `a-goal`, and `start-r`, plus `r-goal`.
Hub `a` is normal and `r` is restricted; goal is normal.

| Step | Settled hub | New information |
| --- | --- | --- |
| Initialize | None | start=0; a, r, goal=infinity |
| Pop start | start | a=1 via start; r=2 via start |
| Pop a | a | goal=2 via a |
| Pop goal | goal | Destination settled at cost 2; stop |

At cost two there may be several queued hubs; deterministic tie ordering can
choose which is popped first. The returned least cost is still two. The route
through r costs three and cannot improve goal.

Follow predecessors from goal: goal → a → start. Reverse that list to obtain
start → a → goal. If goal remains at infinity, return `[]`.

## What heapq does

A min-heap lets us insert a queued state and retrieve the smallest one without
sorting the entire queue every time. `heappush` inserts; `heappop` removes the
smallest. The underlying list is a heap, not a fully sorted list. Only its
minimum is guaranteed at the front.

The current queue entries are `(travel_cost, -priority_count, hub_name)`.
Python compares tuples left to right. For now, imagine every priority count is
zero. The name then provides deterministic ordering between equal scores.

A hub can have multiple queued entries after improvements. The code skips a
hub already in `visited`, so an older queued entry cannot expand it again.
Marking a hub visited at first discovery would be wrong in general Dijkstra:
discovery is a tentative result; popping the best state settles it.

## Why stopping at goal works

Every legal movement increases travel time. When goal is popped at the best
queued score, a not-yet-expanded route cannot produce a cheaper path to it.
Negative movement weights would invalidate that argument. Negative priority
counts do not make travel time negative; see lesson 11 for that distinction.

## Read the code and say it aloud

Read `_initialize_search`, `_movement_cost`, and `find_shortest_path` in
[route_finder.py](../../route_finder.py).

- “Distances store tentative costs; predecessors store how those costs arose.”
- “The heap selects the next best state, not the next drone.”
- “Route reconstruction follows predecessors backward and reverses the result.”

## Try it

If the start-to-goal route contains two restricted intermediate hubs, what is
its cost? Does `len(route) - 1` give the right answer?

**Check your answer:** `2 + 2 + 1 = 5` turns for a normal goal. The route has
three edges, so counting edges would incorrectly give three.

Build checkpoint: find a linear route and test an unreachable destination.
Next: [one drone](07-one-drone.md).
