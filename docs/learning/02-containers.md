# Containers references and object lifetime

Prerequisite: [requirements](01-requirements.md).

A container's behavior should match the meaning of the data you put in it.
The choice between a list, tuple, dictionary, and set is more than syntax.

## Choose by meaning

| Type | Important behavior | Project example |
| --- | --- | --- |
| `list` | Ordered and mutable | A reconstructed route; output lines |
| `tuple` | Ordered, fixed element references | A route used as a dictionary key |
| `dict` | Maps unique keys to values | Hub name to Hub; hub name to distance |
| `set` | Unique members; no sequence meaning | Visited hub names |
| `frozenset` | Immutable set; hashable when members are hashable | An undirected endpoint pair |

“Ordered” means position matters: `["a", "b"] != ["b", "a"]`. For an
undirected connection, either endpoint order means the same link:

```python
first = frozenset(("a", "b"))
second = frozenset(("b", "a"))
assert first == second
```

A frozenset has no `add` or `remove` operation. Its important benefit here is
order-independent identity. Hashability also lets it be a dictionary key, as
in duplicate-link detection. A normal mutable set cannot be a dictionary key.

A tuple is only hashable if its members are hashable. A tuple of strings works;
a tuple containing a list does not. “Immutable container” does not automatically
mean “every nested object is immutable.”

## Frozenset does not mean persistent state

Objects live while references to them remain. A local name and an instance
attribute are two different places to store a reference:

```python
class Example:
    def remember(self):
        temporary = frozenset(("a", "b"))
        self.saved = temporary
```

After the method returns, its local name `temporary` is gone. The object remains
accessible through `self.saved`. The same lifetime principle applies to lists,
dictionaries, and ordinary objects. `frozenset` controls mutability, not lifetime.

In route search, `excluded_connection` is a parameter used for that call.
`self.distances` is an attribute available on the finder after the call. The
finder resets its search attributes before another search.

## Assignment and copying

```python
route = ["start", "a", "goal"]
alias = route
copy = route.copy()
alias[1] = "b"
assert route[1] == "b"
assert copy[1] == "a"
```

Assignment creates another reference. `copy()` creates a new outer container.
A shallow copy still shares nested objects. In the validator, copying position
dictionaries is sufficient because the replay replaces entries; it does not
mutate the referenced Hub objects.

## Read the route notation

`list[list[str]]` means a list of routes, each a list of names.
`tuple[str, ...]` means a tuple with any number of string elements. The dots
are type notation for variable length, not unfinished code. By contrast,
`tuple[str, str]` describes exactly two string positions.

Candidate routes become tuples so they can be dictionary keys:

```python
alternatives = {}
route = ["start", "a", "goal"]
alternatives[tuple(route)] = (2, 0)
```

Inserting the same tuple again replaces its value instead of adding another
identical route. This is deduplication by route contents.

## Understand zip and slicing

```python
best = ["start", "junction", "goal"]
assert best[1:] == ["junction", "goal"]
assert list(zip(best, best[1:])) == [
    ("start", "junction"),
    ("junction", "goal"),
]
```

The slice skips the first element. `zip` pairs elements at the same positions
and stops when the shorter input ends. The result identifies every link in
the route. It returns an iterator, not a prebuilt list of all pairs.

## Read the code and say it aloud

Open [route_finder.py](../../route_finder.py) and
[validation.py](../../parse/validation.py).

- “A route needs order; an undirected link identity does not.”
- “`frozenset` prevents mutation, while references determine lifetime.”
- “Tuple route keys prevent duplicate candidates without losing route order.”
- “`zip(route, route[1:])` turns hub names into consecutive endpoint pairs.”

## Try it

If `a = {1: ["start"]}` and `b = a.copy()`, will
`b[1].append("goal")` also change the nested list visible through `a`?

**Check your answer:** yes. The dictionaries differ, but both reference the
same nested list. Replacing `b[1]` with a new list would not replace `a[1]`.

Next: [objects and types](03-objects-and-types.md).
