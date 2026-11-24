# Represent restricted movement as a state machine

Prerequisite: [one drone](07-one-drone.md).

A state machine has recognizable states and permitted transitions between them.
Restricted travel needs an intermediate state: the drone is no longer at its
source, but has not yet reached its destination. Merely adding two to a turn
counter would fail to represent what occupies the connection in between.

## The transition sequence

```text
At source hub
    → On connection, with a pending restricted destination
    → At restricted destination hub
```

Entering transit takes one turn. Arrival takes the next turn and is mandatory.
The drone cannot wait on the connection for an extra turn.

Consider the supplied one-drone restricted example:

| After turn | location | route_index | in_transit_to | token |
| --- | --- | ---: | --- | --- |
| 0 | start Hub | 0 | None | None |
| 1 | start-restricted Connection | 0 | restricted Hub | D1-start-restricted |
| 2 | restricted Hub | 1 | None | D1-restricted |
| 3 | goal Hub | 2 | None | D1-goal |

The unchanged index during transit is deliberate: the destination has not yet
been reached. The next proposal takes its destination from `in_transit_to`,
advances the route index, and clears the pending destination.

## Read the proposal arguments by meaning

For entering transit, `destination` is a Connection and `connection` is that
same object. These fields mean different things even though their values
coincide: one describes the new location, the other the resource used.
`next_route_index` stays at the source. `in_transit_to` points to the Hub.

For mandatory arrival, `destination` is the pending Hub, `connection` remains
the occupied link, `next_route_index` advances, `in_transit_to` becomes `None`,
and `required=True` prevents the scheduler from treating it as optional waiting.

The union type `Hub | Connection` makes this distinction visible to both the
reader and mypy. A pending destination paired with a non-Connection location
is inconsistent state; the Drone raises an error if it encounters that case.

## Why a reservation is necessary

Suppose two drones approach a restricted hub of capacity one over different
links. Without a destination reservation, both might enter transit because
the hub currently looks empty. Next turn, both would be required to arrive.
At least one rule would have to be broken.

The scheduler therefore treats an in-flight drone as already reserving a
future destination slot. New restricted entries also consume a slot in the
projected count. This conservative policy guarantees room for arrivals; it may
reject some more aggressive arrangements that a future scheduler could prove
safe with deeper time planning.

The implementation counts a restricted connection on both its entry and
arrival turns. A capacity-one link therefore cannot start a follower while
its leader is using that same link to complete arrival.

## Connection label order is not travel direction

A Connection remembers the endpoint order used in the input. That label can
be `restricted-start` even when a drone travels from start to restricted.
Replay interprets the other endpoint relative to the drone's previous location.
It does not assume that the second word in every label is the destination.

## Say it aloud

- “Restricted travel is two state transitions with an explicit transit state.”
- “The index advances on arrival, not on entry into the connection.”
- “Reservations prevent us from accepting a movement we cannot finish legally.”

## Try it

With two drones on `start → restricted → goal`, capacity one everywhere except
start/end, predict the output.

**Check your answer:** five turns:

```text
D1-start-restricted
D1-restricted
D1-goal D2-start-restricted
D2-restricted
D2-goal
```

Verify with the restricted shared-route test in
[test_simulator.py](../../tests/test_simulator.py).
Next: [simultaneous scheduling](09-scheduling.md).
