# DIJ Dijkstra queue state and path reconstruction

Read: [route_finder.py](../../../route_finder.py),
[learning 06](../../learning/06-dijkstra.md). Evaluation links: Valid path,
Movement costs, Graph implementation, Algorithm explanation. Inspect actual
score tuples; the time-only explanation is a teaching simplification.

### DIJ-E01 — Easy · algorithm choice
**Ask:** Why not use ordinary breadth-first search for every map?
**Listen for:** BFS minimizes edge count for uniform weights; restricted entry
costs two while normal costs one. Dijkstra supports these positive weights.
A route with fewer edges can cost more turns.
**Probe:** Give a route with two restricted intermediates and compute its normal-goal cost.

### DIJ-E02 — Easy · search state
**Ask:** Explain distances, previous, visited, and the heap as four different roles.
**Listen for:** Best discovered cost, predecessor for reconstruction, settled
hubs, and next queued state to explore. They are search state, not drone positions.
Infinity means no finite route discovered; start begins at zero.
**Probe:** Which structures reset when the finder searches again?

### DIJ-E03 — Easy · heap
**Ask:** Is the heap list fully sorted after every insertion?
**Listen for:** No; heap invariant places a minimum at the root, and push/pop
maintain it. Popping returns the smallest score, not FIFO order. A sorted-looking
small example does not establish whole-list ordering.
**Probe:** What goes wrong if heappop becomes ordinary pop on that heap list?

### DIJ-M01 — Medium · trace
**Ask:** Trace start→a→end with normal a, versus start→r→end with restricted r.
**Listen for:** Start zero; a one, r two; end via a two versus via r three.
Predecessors reconstruct end→a→start, then reverse. Do not count starting hub
entry or treat coordinates as movement cost.
**Probe:** What if a is blocked?

### DIJ-M02 — Medium · mutation
**Ask:** Remove route.reverse() after reconstruction. What is returned and where
would it be rejected or observed?
**Listen for:** End-to-start names instead of start-to-end; route test fails;
Simulator.traverse_routes rejects endpoint order. A direct consumer might misuse
it otherwise. Cite the actual endpoint validation rather than inventing teleportation.
**Probe:** Does this always crash with an uncontrolled traceback in the CLI?

### DIJ-M03 — Medium · unreachable behavior
**Ask:** Why return [] when goal remains at infinity, and how does that reach the user?
**Listen for:** Empty route/candidates encode unreachable; FleetPlanner raises
ValueError with no-route message; CLI catches and returns status 1 on stderr.
No simulation output or endless search is needed.
**Probe:** What if the only apparent path passes through a blocked hub?

### DIJ-A01 — Advanced · mutation nuance
**Ask:** Remove the visited guard. Must the result become wrong on every input?
**Listen for:** No. Do not claim infinite loops or stale-entry overhead without a
witness. A strong answer notices that every incoming traversal to one destination
has the same entry score here: generic edge-weighted Dijkstra examples of repeated
improvement may require a more general model. Explain the guard as defensive
settled-state logic and distinguish this implementation from general Dijkstra.
**Probe:** With edge-specific weights added, how could stale-score checks help?

### DIJ-A02 — Advanced · proof boundary
**Ask:** Why is it safe to stop when the destination is popped, not when first discovered?
**Listen for:** Pop settles the smallest available score under positive weights;
other paths cannot improve it through a cheaper unprocessed prefix. First
discovery is not generally final in weighted Dijkstra. Explain the lexicographic
extension separately from ordinary negative-weight graphs.
**Probe:** If negative travel costs were introduced, what argument breaks?

### DIJ-A03 — Advanced · change design
**Ask:** Replace Dijkstra with A* using coordinates. What must be true before
Euclidean distance is a safe heuristic here?
**Listen for:** A lower bound on actual remaining cost is needed; arbitrary
connections/coordinates and unit destination costs provide no such geometric
bound. A zero heuristic is safe but offers no guidance. Define units and costs
before adopting a metric; compare validated results.
**Probe:** Construct a long geometric jump connected by one unit-cost edge.
