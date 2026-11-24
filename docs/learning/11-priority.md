# Prefer priority hubs without changing travel time

Prerequisites: [Dijkstra](06-dijkstra.md) and [candidate routes](10-fleet-planning.md).

Priority hubs still cost one turn to enter. Their special behavior is a
preference among otherwise suitable routes. The implementation defines this
precisely: minimize travel time first; among equal-cost routes, maximize the
number of priority-hub entries.

## Use an ordered score

A route's score is:

```python
(travel_cost, -priority_count)
```

Python compares tuples left to right. The second component matters only if
the first components tie. Negating the count lets a min-heap prefer a larger
number of priority visits without giving travel a fake lower cost.

| Route | Travel turns | Priority entries | Score |
| --- | ---: | ---: | --- |
| A | 3 | 0 | (3, 0) |
| B | 3 | 2 | (3, -2) |
| C | 2 | 0 | (2, 0) |

B beats A. C beats both. The preference does not justify spending an extra turn.

Subtracting priority visits directly from time would be a different objective.
For example, `3 - 2 = 1` would make B seem cheaper than C, contradicting the
chosen travel-time-first policy.

## What changed in the search

`distances[name]` still stores time. `priority_counts[name]` stores the count
for the best discovered score. The predecessor must be updated when that full
score improves, including improvements that keep time unchanged.

The queue stores `(time, -priority_count, hub_name)`. When a state is popped,
its negative count is negated back before adding the next priority entry:

```python
priority_count = -negative_priority_count + int(
    neighbour.metadata.zone is ZoneKind.PRIORITY
)
```

`int(True)` is one; `int(False)` is zero. This counts entering the destination
hub if it is priority. The starting hub is not entered by the route, so it does
not add an initial visit.

The candidate sorter uses the same score. Otherwise, search might discover a
preferred route, only for alternative ordering to discard it before the
`max_paths` limit is applied.

## Why Dijkstra is still appropriate

Every traversal increases the first component by at least one. Therefore a
path extension always has a larger full score than its prefix, regardless of
whether the secondary component decreases. Adding a cycle cannot reduce travel
time and cannot improve the route score.

This relies on the project's strictly positive movement costs. It is not a
general justification for negative weights in ordinary Dijkstra, nor for
zero-time cycles that could accumulate unlimited preference rewards.

Hub names resolve otherwise equal heap entries. This gives repeatable behavior,
but it is not a separate requirement to find the globally alphabetically
smallest complete route among all equal-score paths.

## Separate route preference from fleet policy

The fleet planner compares total completion turns for its two trial schedules.
It does not count priority visits across the fleet as another optimization
metric. The route finder supplies preferred candidates; scheduling can still
make another distribution finish sooner.

The supplied maps retained their previous turn counts after this feature.
That does not make the change untested. Focused equal-cost examples exercise
the behavior more directly than a map where the priority branch was already
strictly faster.

## Say it aloud

- “The negative sign adapts a maximize-count preference to minimum ordering.”
- “The tuple makes travel time dominant; it does not mix time and preference.”
- “I update the queue score, stored score, predecessor, and candidate ordering
  consistently.”

## Try it

Which wins: `(4, -3)` or `(4, -1)`? What about `(5, -100)` versus `(4, 0)`?
Why test with the priority branch named `z` and the normal branch named `a`?

**Check your answer:** `(4, -3)` wins the first comparison; `(4, 0)` wins the
second. Swapping alphabetic names demonstrates that priority, not name order,
is responsible for the selected route.

Read [priority route tests](../../tests/test_route_finder.py).
Next: [testing and validation](12-testing.md).
