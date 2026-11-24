# Objects state and type hints

Prerequisite: [containers](02-containers.md).

A class describes a kind of object. An instance is one actual object. In this
project, each Drone instance has its own ID, location, and progress. Graph and
RouteFinder are also objects, but they have different responsibilities.

## Understand self and construction

This is a teaching example, not the full Drone implementation:

```python
class Drone:
    def __init__(self, drone_id: int) -> None:
        self.drone_id = drone_id
        self.location = "start"

    def deliver(self) -> None:
        self.location = "goal"
```

`drone = Drone(1)` creates an instance and initializes it. `self` is the object
receiving a method call. `drone.deliver()` supplies `drone` as `self`. An
attribute such as `self.location` belongs to that instance and remains
available after the method returns.

Two instances can share a Graph reference while keeping separate locations.
That is composition: an object uses other objects rather than inheriting all
of their behavior. A drone **uses** a graph; it is not a special kind of graph.

## Separate map data from changing state

The parsed map describes topology and rules. Those facts should stay stable
during scheduling. Drone location, route progress, and transit destination
change each turn. Keeping these separate prevents a simulation from accidentally
rewriting the map that another trial needs.

A dataclass generates routine methods such as initialization, representation,
and equality from declared fields. `@dataclass(frozen=True)` prevents ordinary
attribute reassignment after construction. It does not recursively freeze
objects stored in fields: `HubMetadata.extra` is still a mutable dictionary.
The code treats parsed values as read-only by convention.

`field(default_factory=dict)` creates a fresh dictionary for each instance.
It avoids sharing one default mutable dictionary between unrelated values.

## Types explain possible values

| Annotation | Meaning here |
| --- | --- |
| `int` | A drone ID or count |
| `list[str]` | Ordered hub names |
| `Hub | Connection` | A drone is at a hub or in transit |
| `Hub | None` | A pending destination exists, or it does not |
| `-> None` | The method returns no useful result |
| `dict[int, list[str]]` | Each drone ID maps to its route |

`None` is a distinct value, not zero or an empty string. For capacity, `None`
means unlimited. For pending transit, it means no transit destination. For
`propose_move`, returning `None` means there is no move after delivery.

Python does not enforce most annotations at runtime. Mypy analyzes them before
execution. Runtime checks such as `isinstance(location, Hub)` establish which
kind of value you actually have and let the type checker narrow a union.

Enums give names to a finite set of choices. `ZoneKind.RESTRICTED` is easier to
reason about than unrelated strings scattered throughout the simulator.
Converting an input string with `ZoneKind(raw_zone)` rejects unknown choices.

## Methods that look different

`@property` exposes a computed value like an attribute. `move.output_name`
computes a label from the destination without requiring `move.output_name()`.
`@staticmethod` marks behavior that belongs with the class but does not use
instance state; `_movement_cost(zone)` is an example.

A leading underscore, such as `_choose_moves`, means internal use by
convention. It is not access control enforced by Python.

## Read the code and say it aloud

Read [models.py](../../parse/models.py) and the Drone and MoveProposal classes
in [simulator.py](../../simulator.py).

- “The map is stable input; each drone owns its changing simulation state.”
- “Type hints document what values are allowed, but parsing still validates
  untrusted text at runtime.”
- “A proposal describes a possible change. Constructing it does not apply it.”

## Try it

Why does `location` need `Hub | Connection` rather than only `Hub`?
Why is a frozen MoveProposal not a frozen Drone?

**Check your answer:** restricted movement has an intermediate connection
state. A frozen proposal prevents reassignment of its fields, but its `drone`
field references a separate mutable Drone object.

Build checkpoint: construct a Hub and inspect its default metadata.
Next: [parsing](04-parsing.md).
