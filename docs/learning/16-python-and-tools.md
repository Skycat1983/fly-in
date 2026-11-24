# Read the remaining Python patterns and use the tools

Prerequisite: the earlier concept lessons. Use this as a reference whenever
syntax distracts you from understanding the algorithm.

## Comprehensions build containers

```python
names = ["start", "middle", "goal"]
distances = {name: float("inf") for name in names}
```

This dictionary comprehension is a short loop assigning an initial value for
each name. List comprehensions create lists; set comprehensions create sets.
They are useful when their output and condition are easy to read. A complex
comprehension can always be expanded into a normal loop while learning.

The simulator's proposal comprehension uses `:=`, the assignment expression:

```python
# Equivalent teaching version of collecting nonempty proposals.
proposals = []
for drone in drones:
    move = drone.propose_move(routes_by_drone[drone.drone_id])
    if move is not None:
        proposals.append(move)
```

The production version binds `move` inside its condition so it can append the
same result without calling `propose_move` twice. `:=` binds a value inside
an expression; it is not an equality comparison. `==` compares values.

## Unpacking and the two uses of a star

`a, b = pair` unpacks two values. In `(start, *hubs, end)`, the star expands
all elements of `hubs` into the new tuple. In `get_connection(*key)`, it expands
a two-element tuple into two positional arguments.

In a function definition, a standalone `*` has a different role:

```python
def search(graph, *, excluded_connection=None):
    return excluded_connection
```

Arguments after that star must be passed by name, making an optional exclusion
explicit at a call site. These stars do not dereference memory as in C.

## Sorting keys and lambdas

`sorted(items, key=...)` computes a comparison key for each item. A `lambda`
is a small anonymous function, useful for expressing that key:

```python
routes = [(4, 0), (3, -2), (3, 0)]
assert sorted(routes, key=lambda score: score) == [(3, -2), (3, 0), (4, 0)]
```

The identity lambda is unnecessary here; it only demonstrates the shape.
In the actual scheduler, the key extracts required status, negated progress,
and drone ID from each MoveProposal. Negation reverses numeric preference
within ascending order; it does not reverse unrelated parts of a tuple.

## Properties decorators and singledispatch

A decorator transforms or registers a function or class when it is defined.
You have already met `@dataclass`, `@property`, and `@staticmethod`.

`@singledispatch` in formatting.py chooses an implementation based on the
runtime type of its first argument. Registered functions format mappings,
sequences, Hub objects, and Connection objects. The mapping and sequence
formatters call `format_value` recursively for nested values.

Recursion is a function calling itself, directly or indirectly, on a smaller
part of a structure. Empty containers and scalar values stop the recursion.
The utility supports ordinary nested data; it does not detect arbitrary
self-referential container cycles. It is a human-readable inspection helper,
not the movement-token protocol used by the CLI.

## Pattern matching and imports

`match record` in the parser distinguishes DroneCount, Hub variants, and
Connection records. Class patterns can inspect fields such as `kind`; this
avoids a long chain of unrelated string tests after records are typed.

The `parse` directory is a Python package. `parse/__init__.py` exposes its
public types, while `.models` and `.syntax` are relative imports within that
package. TypeAlias gives a meaningful name to a longer type expression.
`from __future__ import annotations` postpones annotation evaluation, which is
useful for references to classes defined later in a module.

## Runtime checks and development checks do different jobs

- Tests execute examples and check behavior.
- Flake8 checks style and common static issues; it does not simulate drones.
- Mypy checks consistency with type annotations; it does not prove capacities
  are respected or schedules are optimal.
- Docstrings explain a function or class's contract. Comments explain a local
  decision that is not obvious from the operation itself.

A project can pass type checks and still implement the wrong movement rule.
Use the tools together instead of treating any one as a complete validator.

## Make and virtual environments

The Makefile names repeatable commands. `PYTHON ?= python3` supplies a default
that you can override. `MAP` selects the input. `.PHONY` marks command targets
so a file named `test` does not accidentally suppress the test recipe.

```sh
make test
make lint
make lint-strict
make benchmark
make run MAP=maps/easy/02_simple_fork.txt
```

A virtual environment isolates installed dependencies from other projects.
Activation changes which Python and pip the shell finds. `requirements.txt`
contains development tools here; the simulation uses the standard library.
The `.venv/` directory is ignored by Git.

## Debug one state transition

```sh
make debug MAP=examples/one_drone_restricted.txt
```

At the pdb prompt, `n` executes the next line without stepping into called
functions, `s` steps into a call, `c` continues, `p expression` prints a value,
and `q` quits. At the initial prompt, load the module so pdb can resolve the
method, then set a breakpoint and continue:

```text
!import simulator
b simulator.Drone.apply_move
c
p self.location
p self.route_index
p move.in_transit_to
```

The `!` prefix executes a Python statement in the debugger. At this breakpoint,
inspect the old state and the proposed new state before using `n` to apply each
assignment. See one transition before trying to understand the whole fleet
at once.

## Git records deliberate changes

`git status` shows pending work. `git diff` reviews unstaged changes.
`git add path` stages selected content; `git diff --cached` reviews that staged
snapshot. A commit records it locally. A push transfers commits to a remote
branch. A passing test run is evidence about a particular working tree, so
review changes after testing rather than assuming an old result covers new edits.

## Say it aloud and try it

- “I can expand concise Python into an ordinary loop to explain its behavior.”
- “Types, style checks, and behavioral tests answer different questions.”
- “A commit is a local snapshot; a push publishes commits to a remote.”

Why would calling `propose_move` once in a comprehension condition and again
in its output expression be undesirable even if it currently has no side effects?

**Check your answer:** it duplicates work and assumes repeated calls always
behave identically. Binding one result makes the intended operation explicit
and avoids surprising behavior if the method changes later.

Next: [walkthrough and rehearsal](17-walkthrough-and-rehearsal.md).
