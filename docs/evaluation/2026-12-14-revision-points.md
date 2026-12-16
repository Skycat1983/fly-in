# Fly-in evaluation revision points — 2026-12-14

Session: oral evaluation rehearsal, from preliminaries through the opening of
Dijkstra's algorithm. Source baseline: GitHub main, `eb2ab6e`.
This is a revision record, not a grade or a claim that the official submission
has been verified. See [evaluation sheet](../../fly-in-evaluation.md),
[examiner pack](README.md) and [audit](audit.md).

## 1. Project purpose and output

**Question:** Explain the project in broad terms.

Fly-in reads a map of connected zones and routes a fleet from the start hub to
the end hub in as few simulation turns as possible, subject to zone types,
movement costs, hub occupancy and link capacity. Dijkstra finds candidate
routes; fleet planning and simulation handle the multi-drone problem.

The default output is a schedule: one line per turn, with space-separated
movement tokens such as `D1-roof1` or `D1-start-roof1` for restricted transit.
Waiting drones are omitted. Optional terminal visualization replays the
schedule and shows positions, movement and delivery progress. The number of
turns measures fleet completion time. No hypothetical end user is required.

**Follow-up:** Why can a longer route reduce total turns?

A shortest route for one drone may become congested when many use it. Limited
hub and connection capacity forces waiting. A longer alternative can allow
more simultaneous movement and reduce the time until the last drone arrives.
Individual travel time and fleet completion time are different objectives.

**Session observation:** Both concepts were substantially understood; revise
the wording and explicitly distinguish route from schedule.

## 2. Object-oriented structure

**Question:** What are the responsibilities of the main classes?

| Component | Responsibility |
| --- | --- |
| InputParser / RecordParser | Read and assemble the map / parse individual records |
| Graph | Index parsed hubs and links for efficient lookup |
| RouteFinder | Find a least-cost route and alternative candidate routes |
| FleetPlanner | Compare route allocations and select the shorter valid trial schedule |
| Simulator | Decide which proposed moves can occur each turn and apply them |
| Drone | Own individual movement state and propose/apply moves |
| TerminalRenderer | Replay a completed schedule for display |
| ScheduleValidator | Independently replay and check output in tests and benchmarks |

In particular, FleetPlanner compares an all-on-best-route trial with a
round-robin assignment across candidates; shared wins ties and is the fallback
if the spread trial fails. Simulator determines **when** a drone may move,
not which candidate routes should be discovered. The planner selects a
schedule; the renderer does not make scheduling decisions.

**Question:** Why separate these responsibilities rather than put everything
in one class?

Single responsibility and separation of concerns improve readability,
maintainability and testability. For example, route search can be changed
without rewriting the simulator if the route contract remains unchanged.
Each component can be tested independently. Shared map/graph data is distinct
from mutable per-drone state. Small stateless module-level helper functions
are used where appropriate; the evaluation's interpretation of completely OOP
still warrants discussion, rather than inventing unnecessary inheritance.

**Session observation:** Main roles and readability understood. Revise the
precise FleetPlanner/Simulator distinction and the other two benefits.

## 3. Type safety and development tools

**Question:** What does dynamically typed mean, and how is type safety achieved?

Python values have runtime types, but a variable name can be rebound to a value
of another type. Type annotations are not generally enforced by Python at
runtime. This is broadly analogous to JavaScript plus TypeScript's static
checking, though the languages' mechanisms differ.

This project uses annotations, typed dataclasses, enums and mypy. **It does
not use Pydantic.** The parser separately validates actual external map data
at runtime. A typed dataclass alone does not guarantee that its values satisfy
domain rules, such as positive capacity.

**Question:** What is the difference between flake8 and mypy?

- flake8 checks style and common static coding problems (line lengths,
  indentation, unused imports, undefined names).
- mypy checks consistency of annotated types: arguments, assignments, return
  types, and other uses. It is not merely checking whether annotations exist.
- Neither tool enforces types at runtime; neither proves simulation correctness.

The sheet requires both checks to pass as stop conditions. Unit tests exercise
behavior, whereas static checks analyze source. Run the required lint commands
before the real evaluation; this conversation did not rerun them.

**Session observation:** High-priority revision: confusion with Pydantic;
distinguish static checking from runtime validation and type declaration from
type consistency. Flake8's style role was understood.

## 4. Custom graph implementation

**Question:** How is the graph stored internally?

See [graph.py](../../graph.py). Two dictionary-based indexes:
- `hubs_by_name: dict[str, Hub]` maps names to Hub objects.
- `adjacency_by_name: dict[str, dict[str, Connection]]` maps each hub name
  to its neighbours' names and the associated Connection objects.

This is an adjacency-list representation implemented using dictionaries.
Specific hub/connection lookups are average O(1); enumerating neighbours is
O(degree of the hub), not O(1). The indexes avoid scanning all connections on
every lookup. No forbidden graph library is used.

**Question:** How does the graph support bidirectional connections?

In the constructor, each parsed connection is registered twice:

```python
self.adjacency_by_name[connection.source][connection.destination] = connection
self.adjacency_by_name[connection.destination][connection.source] = connection
```

Both entries reference the same Connection object. They do not represent two
independent links or independent capacities. `get_neighbours` reads the index
after it has been built; it does not establish bidirectionality.

**Question:** Why store the Connection object rather than only neighbour names?

The simulator needs `connection.metadata.max_link_capacity` to enforce how
many drones can traverse that link simultaneously. Direct indexing gives
access to the link and its metadata. The graph exposes `get_hub`,
`get_neighbours` and `get_connection`.

**Session observation:** Dictionary lookup and link capacity understood.
Revisit constructor registration versus neighbour retrieval, and the shared
object reference.

## 5. Makefile

**Question:** Name and explain the five mandatory targets.

| Target | Purpose in this repository |
| --- | --- |
| install | Install development dependencies from requirements.txt using pip |
| run | Execute main.py with the selected map |
| debug | Execute main.py through Python's pdb debugger |
| clean | Remove temporary caches, e.g. __pycache__, .pytest_cache and .mypy_cache |
| lint | Run flake8 and mypy with the subject's required flags |

`make visualize`, `make test`, `make benchmark` and `make lint-strict` are
additional targets, not among the five mandatory ones. The simulation uses
the standard library at runtime. `clean` does **not** uninstall dependencies.

The Makefile's lint recipe runs:

```sh
python3 -m flake8 .
python3 -m mypy . --warn-return-any --warn-unused-ignores \
    --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
```

**Session observation:** Four mandatory names recalled; debug missed and
visualize mistaken for a mandatory target. Revise clean versus uninstall,
and lint running both tools.

## 6. Parser: flow, defaults and errors

**Question:** Trace the input from command line to Graph.

1. `main.py` uses argparse to process CLI arguments and obtains a Path.
2. `InputParser._read_lines` opens the file with a context manager, enumerates
   source lines from 1, strips comments and whitespace, skips empty lines,
   and yields meaningful lines with their original line numbers.
3. `RecordParser.parse` splits the record prefix and body at the colon and
   uses a dispatch dictionary to call the matching record parser. Helpers
   convert coordinates, metadata and integers. The result is a DroneCount,
   Hub or Connection object.
4. `InputParser.parse` collects records, checks count/start/end presence and
   duplication and assembles a MapDefinition. It calls `validate_map` to check
   whole-map relationships and capacities, then returns the validated result.
5. `main.py` passes that object to Graph only after successful parsing.

Sources: [main.py](../../main.py), [parser.py](../../parse/parser.py),
[records.py](../../parse/records.py), [syntax.py](../../parse/syntax.py),
[validation.py](../../parse/validation.py), [models.py](../../parse/models.py).

**Question:** Why distinguish record-level parsing from whole-map validation?

One record can be well formed but invalid in relation to others. Examples:
duplicate hub names, duplicate connections (A-B equals B-A), duplicate start
or end records, and links referencing undefined or not-yet-defined hubs.
Individual syntax problems include noninteger coordinates, malformed brackets
and invalid zone types. Some whole-map constraints are checked during assembly
rather than in the final validate_map function.

**Question:** What are the required defaults?

| Field | Default |
| --- | --- |
| zone | normal |
| color | None (no configured color) |
| max_drones for ordinary hubs | 1 |
| max_link_capacity | 1 |

Start and end hubs have unlimited occupancy; their max_drones metadata is
ignored, even if an otherwise invalid capacity value is supplied. The subject
requires those semantics. Representing unlimited capacity with Python None
is a design choice.

**Question:** How are errors handled and the simulation prevented from running?

RecordParser and syntax helpers raise InputFormatError for invalid record
contents; InputParser and validate_map raise it for assembly/relationship
errors. InputFormatError subclasses ValueError. The main function catches
OSError, UnicodeError and InputFormatError around parsing, prints a clear
message to stderr and returns exit status 1 before Graph or simulation is
constructed. Line numbers are included where available. This is controlled
termination, not continuing past bad input.

Required rejection cases include missing or invalid count, missing/duplicate
start or end, invalid zone type, invalid regular-hub or connection capacity,
duplicate hub/link, undefined endpoint, and malformed syntax. Count and
applicable capacities must be positive integers.

**Session observation:** InputParser versus RecordParser and duplicate names
understood. Revise validation stages, mandatory defaults, endpoint exceptions,
and raise/catch/stderr/exit sequence.

## 7. Dijkstra: opening algorithm discussion

Source: [route_finder.py](../../route_finder.py), especially
`_initialize_search`, `find_shortest_path`, `_movement_cost` and
`find_candidate_paths`.

**Question:** How does Dijkstra decide which hub to visit next?

The heap-based priority queue contains tuples
`(distance, negative_priority_count, hub_name)`. Python heapq pops the
smallest tuple. Distance is accumulated movement time, not coordinate
distance. Equal travel times favor more priority hubs; hub name breaks
remaining ties deterministically.

Initialization resets distances to infinity, start distance to zero,
priority counts to zero, predecessors to None, and visited to an empty set.
It pushes the start with score (0, 0, start_name).

The loop pops the best queued entry, skips already visited hubs, marks the
new hub visited, and stops if it is the destination. It examines neighbours,
skipping excluded links and blocked zones. Normal/priority entry costs one;
restricted entry costs two.

**Revision focus: relaxation**

For each accessible neighbour, compute the candidate distance as the popped
distance plus the cost of entering that neighbour. Compute the candidate
priority count by adding one if the neighbour is a priority zone. Compare
the candidate score with the neighbour's existing best score:
`(new_distance, -priority_count)`. If strictly better, update distance,
priority count and predecessor, then push the new tuple. Otherwise leave
existing state unchanged. A heap can contain multiple entries for the same
hub; the visited set prevents reprocessing a finalized hub.

Example: if the current hub has distance 4 and its restricted neighbour has
a recorded distance 8, the candidate distance is 6. Update the record to 6,
store the current hub as predecessor, and push the new score. An existing
distance of 5 would not be replaced by 6.

**Unanswered question at the session's stopping point: what does finalized mean?**

A tentative distance is the best cost discovered so far, not necessarily
the true minimum. When a hub is first popped with the best score, its
shortest travel cost is settled: no later route can improve it under these
positive entry costs. Every predecessor on an equal-cost route has a
strictly smaller travel cost, so the priority tie-break is settled too in
this implementation. The hub is marked visited. This does not mean a drone
has physically visited it; it is a search-state concept.

The queue may still contain stale entries from earlier, worse discoveries.
Those are skipped when popped. Do not mark a hub finalized merely because
it has been discovered or pushed onto the heap.

After reaching the destination, the predecessor chain reconstructs the route
backwards, then reverses it. Unreachable returns an empty list. This last
paragraph is supporting context for the next rehearsal, not an assessed
answer from this session.

**Session observation:** The learner recalled heap initialization, loop,
visited check, destination check, excluded links and blocked zones. They
explicitly requested more detail about neighbour cost updates and asked what
finalized means. Resume there before moving on.

## Next session

Start with a small Dijkstra heap/relaxation trace and distinguish discovered,
tentative and finalized. Then cover reconstruction, alternative candidates,
priority ties and the distinction between routing and scheduling. Return to
the sheet's mechanics section (hub occupancy, movement costs, link capacity),
which was skipped when the conversation moved from parser errors directly
to Dijkstra. Remaining evaluation sections are not assessed by this note.

Before actual submission, verify the official Vogsphere revision and allowed
file scope; GitHub study material is not evidence of official submission.
No tests were rerun, no live-coding task was performed and no actual grade
was assigned in this rehearsal.
