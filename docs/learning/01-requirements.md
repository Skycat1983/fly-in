# Turn the requirements into invariants

Prerequisite: [build roadmap](00-build-roadmap.md).

An invariant is a condition that must remain true at a particular boundary.
For example, after committing a simulation turn, an ordinary hub cannot hold
more drones than its capacity. Thinking in invariants makes the project easier
to design and test than thinking only in terms of the final printed answer.

## Name the things before choosing algorithms

A **hub** is a place a drone can occupy. A **connection** permits movement between
two hubs. A **drone** has an identity and a changing location. A **turn** is one
discrete time step. A **route** is an ordered sequence of hubs. A **schedule**
assigns actual movements to turns.

A route may be `start → a → goal`, yet a drone can spend several turns waiting
at start. The route stays the same; the schedule changes.

## Write the important rules precisely

| Boundary | Invariant |
| --- | --- |
| Parsed map | Exactly one start and one end; names are unique |
| Parsed map | Links reference known, previously defined hubs |
| Parsed map | Drone count and applicable capacities are positive |
| Proposed move | The destination is adjacent and not blocked |
| Committed turn | Hub occupancy and connection usage fit their capacities |
| Restricted transit | A drone that entered transit arrives on the next turn |
| Output turn | A drone appears at most once; waiting drones are omitted |
| Completed schedule | Every drone has reached the end |

Start and end hubs have unlimited occupancy. That is a specific domain rule,
not a reason to set every capacity to a very large arbitrary number.

## Separate movement cost from occupancy

Entering a normal or priority hub costs one turn. Entering a restricted hub
costs two. A blocked hub cannot be entered. These describe **time**.

`max_drones` limits the number of drones at a hub. `max_link_capacity` limits
simultaneous use of a connection. These describe **capacity**. A cheap route
can have poor throughput if many drones compete for a narrow link.

Coordinates describe where hubs are drawn or located. They do not determine
travel time in this project. Negative coordinates are therefore valid and do
not create negative edge weights.

## Example to trace on paper

Suppose D1 occupies `middle`, capacity one, and D2 occupies `start`.
Both connections have capacity one:

```text
start — middle — goal
```

This turn can contain `D1-goal D2-middle`. D1's departure frees middle's space
in the same turn. Checking D2 against only the old occupancy would incorrectly
make it wait.

This is why a simulation needs a clear turn boundary: collect proposals from
one state, decide using projected counts, then apply accepted changes together.

## Validity and optimization are different questions

A valid schedule obeys the rules. A faster valid schedule has a smaller number
of turns until the final delivery. A schedule can be valid and inefficient.
A short-looking schedule that teleports a drone or overfills a hub is invalid.

The validator checks validity. Benchmarks compare valid completion times with
reference targets. Neither test alone proves that no better schedule exists.

## Read the code

Open [map types](../../parse/models.py), then
[the simulator](../../simulator.py). Locate the values representing zone kind,
capacity, location, and pending transit. Do not try to read every method yet.

## Say it aloud

- “A route answers where; a schedule answers when.”
- “Destination zone type determines travel time. Capacity determines whether
  competing movements fit.”
- “I check correctness before comparing completion times.”

## Try it

A drone enters a restricted connection in turn 4. May it stay there through
turn 5 because its destination is occupied?

**Check your answer:** no. It must arrive in turn 5. The scheduler must reserve
space before allowing entry in turn 4, rather than discover the problem later.

Build checkpoint: describe a three-turn restricted route without code.
Next: [containers and references](02-containers.md).
