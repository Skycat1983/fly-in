# Schedule simultaneous movements with capacity constraints

Prerequisite: [restricted transit](08-restricted-transit.md).

With several drones, proposing a legal individual movement is insufficient.
Two individually reasonable proposals may overfill the same hub or connection.
The scheduler must decide which set of moves can happen together.

## The four phases of a turn

1. Propose moves using the unchanged turn-start state.
2. Select moves whose combined effect respects capacity.
3. Apply all accepted moves.
4. Record accepted movements in drone-ID order.

Output order is not execution order. `D1-b D2-a` describes simultaneous moves,
even though D1's token appears first.

## The projected occupancy equation

For a hub, start with current occupants plus pending restricted reservations.
Subtract accepted departures. Add accepted new arrivals and new restricted
reservations. A mandatory arrival replaces its already-counted reservation,
so it does not add another slot to this combined total.

```text
projected slots = current occupants + existing reservations
                  - accepted departures + new incoming commitments
```

Compare this value with capacity. Start/end capacity is `None`, so those hubs
are exempt. Count connection use across both directions and compare against
one shared `max_link_capacity`.

`Counter` is convenient because a missing key has count zero. The scheduler
uses counters for projected hub use and link use rather than manually
initializing every possible counter entry.

## Why the old sequential check failed

A and B each have capacity one. D1 is at A and wants B. D2 is at B and wants A.
The connection has capacity two.

| Hub | Old occupants | Departures | Arrivals | Final occupants |
| --- | ---: | ---: | ---: | ---: |
| A | 1 | 1 | 1 | 1 |
| B | 1 | 1 | 1 | 1 |

Both moves fit. A sequential check sees B full and rejects D1, then sees A full
and rejects D2. The error is checking against incomplete projections.

The current scheduler begins with **all proposals tentatively accepted**. It
can therefore see both departures before deciding whether a conflict exists.

## Resolve conflicts by removing proposals

Proposals are sorted by:

```python
(not move.required, -move.drone.route_index, move.drone.drone_id)
```

`False` sorts before `True`, so required arrivals come first. A larger route
index sorts earlier after negation; lower IDs break further ties. Route index
is a deterministic heuristic, not an estimate of remaining travel time across
different routes.

The scheduler computes projected counts. If any hub or link exceeds capacity,
it scans from the least-preferred end and removes one conflicting optional
move. Then it computes all counts again. Required arrivals are never removed.

Why recompute? If D1's departure from A is removed, A no longer frees a slot.
A previously acceptable incoming move into A may now overflow it. Removing one
conflict can expose another. Each pass removes a proposal, so the loop terminates.

## A conflict that cannot be solved by swapping

Repeat the A/B example with link capacity one. The simultaneous swap would
use the connection twice, so it is invalid. If both hubs have capacity one,
neither drone can move alone either. With these fixed routes and this state,
waiting cannot resolve the deadlock.

The simulator reports a stuck schedule if no proposals remain accepted.
For automatic planning, a failed spread trial falls back to the shared-route
plan. This is different from claiming arbitrary route assignments never deadlock.

## Boundaries and limitations

The pruning method guarantees that its accepted set fits the checked
constraints. It does not guarantee the largest possible accepted set or the
best complete fleet schedule. Removing a particular move can lose opportunities
that a different choice would retain. The current implementation deliberately
uses a bounded, deterministic policy that can be tested and explained.

## Read the code and say it aloud

Read `_choose_moves` and `traverse_routes` in [simulator.py](../../simulator.py).
Read opposing-traffic and restricted-contention tests in
[test_edge_cases.py](../../tests/test_edge_cases.py).

- “I check the final effect of simultaneous moves, not just current occupancy.”
- “A canceled departure may invalidate another arrival, so I recompute.”
- “Required arrivals consume an existing reservation rather than a second slot.”

## Try it

Three drones propose entry into an empty normal hub of capacity two. All have
the same route index and distinct incoming links. Which waits? What if the
highest-ID drone is a mandatory restricted arrival instead?

**Check your answer:** the highest-ID optional move is removed first. A
mandatory arrival is protected regardless of its ID; the lowest-preference
conflicting optional move is removed instead.

Next: [candidate routes and fleet plans](10-fleet-planning.md).
