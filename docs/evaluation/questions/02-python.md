# PY Python containers references and expressive syntax

Read: [route_finder.py](../../../route_finder.py),
[formatting.py](../../../formatting.py), [learning 02](../../learning/02-containers.md),
[learning 16](../../learning/16-python-and-tools.md). Evaluation links: OOP,
Type safety, Code quality, Algorithm explanation. Go beyond memorized definitions
by asking for the value after an operation.

### PY-E01 — Easy · containers
**Ask:** Why is a route a list or tuple, while an undirected link can be a frozenset?
**Listen for:** Route order matters; endpoint order does not. Lists mutate,
tuples preserve order and can be keys when elements are hashable; frozensets
are immutable unordered sets. Neither type automatically gives persistent state.
**Probe:** Does frozenset(('a', 'b')) equal frozenset(('b', 'a'))?

### PY-E02 — Easy · lifetime
**Ask:** Does a local frozenset remain in class state after a method returns?
**Listen for:** Only if something retains a reference, such as self.saved or a
returned value held by a caller. Immutability concerns changes, not lifetime.
Local variables and instance attributes have different storage/lifetime roles.
**Probe:** Would the same answer apply to a list?

### PY-E03 — Easy · syntax
**Ask:** Explain zip(route, route[1:]) and tuple[str, ...] with a three-hub example.
**Listen for:** Adjacent pairs (start,a), (a,end); zip stops at shorter input;
slice omits the first element. Ellipsis in the annotation means variable-length
string tuple, not unfinished code or exactly three values.
**Probe:** What pairs result for an empty or single-hub route?

### PY-M01 — Medium · aliasing
**Ask:** If next_positions = positions replaces positions.copy(), what changes?
**Listen for:** Both names refer to the same dictionary. Updates during replay
can alter the turn-start snapshot, undermine transactional validation, and
leave partial state after an error. No guarantee every current fixture fails;
request a test that distinguishes aliasing or turn-order dependence.
**Probe:** Why is the existing shallow copy sufficient for replacing frozen Hub references?

### PY-M02 — Medium · code translation
**Ask:** Expand the proposal comprehension with := into an ordinary loop.
**Listen for:** Call propose_move once per drone, bind result, append only if
not None. The walrus binds within an expression; == compares. Preserve the
route lookup for each drone rather than accidentally using one shared path.
**Probe:** Why avoid calling propose_move twice even if currently side-effect free?

### PY-M03 — Medium · ordering
**Ask:** Predict sorted([(3, -1, 'z'), (2, 0, 'b'), (3, -2, 'a')]).
**Listen for:** (2,0,b), (3,-2,a), (3,-1,z). Comparison is lexicographic, not a
sum. This explains multiple criteria in heaps and sorting. Negating one numeric
field changes only that field's preference.
**Probe:** What if time and count both tie but names differ?

### PY-A01 — Advanced · mutation and hashing
**Ask:** If candidate dictionary keys become route lists, what happens? Would
wrapping a list inside a tuple make it safe?
**Listen for:** Insertion raises TypeError: unhashable list. A tuple is hashable
only when its elements are; tuple-of-list is still unhashable. tuple(route)
works because its elements are strings. Compare identity versus content keys.
**Probe:** Why could an immutable container still contain mutable objects?

### PY-A02 — Advanced · dispatch and recursion
**Ask:** How does format_value choose the Hub handler, and what happens on a
list that contains itself?
**Listen for:** singledispatch selects from runtime type of first argument;
registered mapping/sequence handlers recursively call format_value. Scalar/empty
cases terminate ordinary nesting. Cyclic containers are not handled and can
recurse indefinitely until RecursionError; not the movement-token pipeline.
**Probe:** Propose cycle detection without changing normal indentation semantics.

### PY-A03 — Advanced · change design
**Ask:** Replace the eager candidate list with an iterator. Which callers would
need reconsideration rather than just changing the type hint?
**Listen for:** FleetPlanner uses truthiness, len, indexing and modulo; repeated
trials must have stable reusable routes. A generator is consumable and lacks
those operations. Either materialize once or redesign assignment and failure
handling. Type hints alone do not provide runtime behavior.
**Probe:** Where would laziness actually reduce memory in the present design?
