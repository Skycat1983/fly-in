# Learn Fly-in from the beginning

This is a guided reconstruction of the project, starting with the problem and
ending with a simulation you can explain, test, and demonstrate. You only need
basic familiarity with variables, functions, `if`, and loops. The Python
features used beyond that are introduced where they become useful.

The goal is to be able to explain **why each piece exists**, trace its state by
hand, and make a small change without guessing. Reading every source file in
alphabetical order is less useful than building one working behavior at a time.

For interactive practice after reading, use the
[voice examiner pack](../evaluation/README.md). It adds easy/medium/advanced
questions, mutation predictions, design exercises, and the exact evaluation's
live-coding drill. Read the [audit](../evaluation/audit.md) for the newer sheet's
performance criteria; older subject targets below are not the same table.

## How to use these lessons

1. Read the [build roadmap](00-build-roadmap.md) first.
2. Follow the numbered lessons. Open the linked source only after reading the
   concept, then trace the example alongside the implementation.
3. Say the talking points aloud in your own words. Treat them as prompts,
   not a script you must memorize.
4. Attempt each exercise before reading its answer. A wrong prediction tells
   you which concept needs another pass.
5. If rebuilding, work in a separate practice directory or branch. The build
   checkpoints describe a teaching sequence, not instructions to dismantle the
   working project. Illustrative snippets are labeled; they are not replacement
   production implementations.

Run shell commands from the **repository root** unless stated otherwise.
Run small Python examples in `python3`, or place them in a temporary practice
file. Current source links refer to this repository, not copied implementations.

## Reading order

| Lesson | Question it answers |
| --- | --- |
| [00 Build roadmap](00-build-roadmap.md) | In what order would I construct this? |
| [01 Requirements and invariants](01-requirements.md) | What must always be true? |
| [02 Containers and references](02-containers.md) | Why lists, tuples, dictionaries, sets, and frozensets? |
| [03 Objects and types](03-objects-and-types.md) | What are classes, state, dataclasses, enums, and type hints? |
| [04 Parsing and errors](04-parsing.md) | How does text become trusted program data? |
| [05 Graph representation](05-graphs.md) | What do nodes, edges, weights, and adjacency mean here? |
| [06 Dijkstra and heaps](06-dijkstra.md) | How do we find and reconstruct one cheapest route? |
| [07 One drone and state transitions](07-one-drone.md) | How does a route become movement? |
| [08 Restricted transit](08-restricted-transit.md) | How do we represent a move spanning two turns? |
| [09 Simultaneous scheduling](09-scheduling.md) | How do drones share capacity without sequential-update errors? |
| [10 Candidate routes and fleet plans](10-fleet-planning.md) | Why might several routes beat the best individual route? |
| [11 Priority tie-breaking](11-priority.md) | How can we prefer zones without changing travel costs? |
| [12 Validation and testing](12-testing.md) | How can we detect bugs without trusting the simulator? |
| [13 Command line and output](13-cli.md) | How does a user run this and interpret its output? |
| [14 Terminal rendering](14-rendering.md) | How do movement lines become animation? |
| [15 Complexity and optimization](15-complexity.md) | What grows when maps or fleets get larger? |
| [16 Python patterns and development tools](16-python-and-tools.md) | What do the remaining syntax and tools mean? |
| [17 Walkthrough and oral rehearsal](17-walkthrough-and-rehearsal.md) | Can I connect everything and defend the design? |

## Find a concept quickly

- `frozenset`, object lifetime, copying, tuple keys, `zip`, and `...`: lesson 02.
- `self`, attributes, `None`, `isinstance`, `Enum`, and `frozen=True`: lesson 03.
- `with`, `yield`, exceptions, line numbers, and metadata: lesson 04.
- Neighbors, undirected links, and destination-dependent costs: lesson 05.
- `heapq`, relaxation, predecessors, and visited nodes: lesson 06.
- Propose/apply separation, union types, and required arrivals: lessons 07–09.
- `max_paths`, modulo assignment, bottlenecks, and fallback: lesson 10.
- Tuple ordering and negative priority counts: lesson 11.
- Independent replay, mocks, regression tests, and benchmarks: lesson 12.
- stdout, stderr, exit codes, and `__main__`: lesson 13.
- ANSI, TTY detection, `finally`, and replay state: lesson 14.
- Big O, memory, caching, and heuristic limitations: lesson 15.
- Comprehensions, walrus operator, decorators, `singledispatch`, Make, mypy,
  flake8, pdb, virtual environments, and Git: lesson 16.

## Current implementation boundaries

The course describes the current implementation, including the simultaneous
projection and conflict-pruning scheduler. Older progress checkpoints describe
previous versions; they are useful history, not the current algorithm.

A path search optimizes an individual route. Fleet planning compares two trial
assignments. Neither the passing benchmark targets nor the validator proves
that every schedule uses the fewest possible turns. The renderer displays a
completed schedule; it is not an interactive controller for the simulator.

For a short presentation after studying, use the existing
[talking points](../talking-points.md). For setup, use the
[root README](../../README.md). For implementation history, use the
[progress board](../progress/README.md).
