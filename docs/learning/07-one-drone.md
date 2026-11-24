# Turn a route into one drone moving

Prerequisite: [Dijkstra](06-dijkstra.md).

A route is data. It does not execute itself. To animate or schedule a drone,
we need state that says where it is now and how far it has progressed along
that route. Begin with a route containing only normal hubs.

## The smallest useful state

The actual Drone stores:

- `drone_id`: identity, stable throughout the run.
- `graph`: access to hub and connection objects.
- `location`: the current Hub or Connection.
- `route_index`: the index of the last reached hub in the assigned route.
- `in_transit_to`: a pending restricted destination or `None`.

The route itself is passed into `propose_move(path)`. The simulator owns the
mapping from drone IDs to routes. This keeps route assignment outside the
Drone object's movement logic.

For `path = ["start", "middle", "goal"]`, start at index zero. A normal move
looks up `path[route_index + 1]`, finds the connecting edge, and proposes index
one. After acceptance, the drone is at middle and its index is one.

## Proposing is different from applying

`propose_move` returns a MoveProposal. It contains the destination, used
connection, next route index, pending transit destination, and whether the
move is mandatory. It does not modify the Drone.

`apply_move` copies the accepted proposal's new state into the Drone. This
separation seems unnecessary for one drone, but becomes essential with a
fleet: all proposals must describe the same turn-start state.

Imagine instead updating each drone immediately inside the proposal loop.
Later drones would see a different world from earlier drones. Changing drone
iteration order could change which moves appear possible before any deliberate
scheduling policy is applied.

## Trace normal movement

| Point | location | route_index | pending destination |
| --- | --- | ---: | --- |
| Initial | start Hub | 0 | None |
| First proposal | Still start Hub | Still 0 | Still None |
| After applying first proposal | middle Hub | 1 | None |
| After applying second proposal | goal Hub | 2 | None |
| Next proposal request | goal Hub | 2 | None; method returns None |

Returning `None` after delivery means no additional movement token. It also
helps the simulator stop when no drones have any remaining proposals.

`move_one_turn` combines proposal and application for isolated-drone tests.
It is not the fleet capacity-checking entry point. The fleet simulator calls
`propose_move`, selects a set of moves, and then calls `apply_move`.

## Output is a representation of an accepted event

For an accepted normal move, `output_name` is the destination hub's name.
`format_movement(1, "middle")` produces `D1-middle`. The output line records
what happened this turn; it is not an instruction to the route finder.

In the current CLI, the entire schedule is generated before it is printed or
replayed visually. The simulator therefore accumulates `turn_lines`, and the
number of those lines equals its completed turn count.

## Read the code and say it aloud

Read Drone, MoveProposal, and `Simulator.traverse` in
[simulator.py](../../simulator.py), then [test_drone.py](../../tests/test_drone.py).

- “The route index refers to a reached hub, not an elapsed turn count.”
- “A proposal is data about a possible next state.”
- “Only accepted proposals change drone state.”

## Try it

Call `propose_move` twice without applying either result. Should the second
proposal skip ahead to the following hub?

**Check your answer:** no. Both describe the same next move because the Drone
has not changed. Applying the first result is what advances its state.

Build checkpoint: reproduce the one-drone linear example and stop exactly at
delivery. Next: [restricted transit](08-restricted-transit.md).
