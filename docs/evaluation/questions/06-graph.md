# GR Graph representation and identity

Read: [graph.py](../../../graph.py), [models.py](../../../parse/models.py),
[learning 05](../../learning/05-graphs.md). Evaluation links: Graph implementation,
Valid path, Connection capacity. Tests: test_graph.py, test_route_finder.py.

### GR-E01 — Easy · definitions
**Ask:** Identify a vertex, edge, neighbor, path, and weight in this project.
**Listen for:** Hub, Connection, adjacent Hub, ordered reachable sequence, and
cost of entering the destination. Names identify hubs; coordinates and colors
are metadata, not connectivity. A path does not yet specify fleet timing.
**Probe:** Can two equally positioned hubs be disconnected?

### GR-E02 — Easy · lookup
**Ask:** What do hubs_by_name and adjacency_by_name store?
**Listen for:** Name→Hub and name→neighbor-name→Connection. Graph.get_neighbours
returns Hub objects; get_connection returns the shared Connection. Avoid
confusing an adjacency entry with a newly copied independent link.
**Probe:** Why index once instead of rescanning raw connection records for every move?

### GR-E03 — Easy · direction
**Ask:** An edge joins a normal hub and a restricted hub. What does each direction cost?
**Listen for:** Two entering restricted, one entering normal; topology is
bidirectional but traversal cost is destination-dependent. The link's capacity
remains shared across both directions.
**Probe:** Is that the same as two independent one-way capacity channels?

### GR-M01 — Medium · mutation
**Ask:** Comment out the reverse adjacency assignment in Graph.__init__.
What input exposes it most clearly?
**Listen for:** Define a connection in reverse textual order from the needed
travel direction, e.g. end-start on a direct route. Forward-only indexing then
reports no route or missing link. Some maps still pass if their text happens
to align with travel direction.
**Probe:** Which existing graph test should detect the change?

### GR-M02 — Medium · disconnected nodes
**Ask:** Why initialize an empty adjacency dictionary for every hub, even isolated ones?
**Listen for:** Neighbor lookup for isolated known hubs safely returns no neighbors;
otherwise dictionary access could raise KeyError. Unreachable is a meaningful
routing result rather than a graph storage crash.
**Probe:** Distinguish unknown hub name from known hub with no links.

### GR-M03 — Medium · capacity identity
**Ask:** How is one undirected link counted consistently when different drones
traverse it in opposite directions?
**Listen for:** Both graph lookups reference the same Connection with stable stored
source/destination order, so scheduler uses the same tuple key. Validator uses
frozenset lookup and the returned link's canonical stored tuple for counting.
**Probe:** What bug appears if counts use each drone's travel-direction tuple instead?

### GR-A01 — Advanced · representation tradeoff
**Ask:** Compare adjacency dictionaries with an adjacency matrix for these maps.
**Listen for:** Sparse storage O(V+E) versus matrix O(V²); dictionary lookup and
neighbor iteration suit actual connections. Discuss dense graphs, indexing,
capacity payloads, memory and average-case lookup rather than declaring one
representation universally best.
**Probe:** How do isolated hubs appear in either design?

### GR-A02 — Advanced · change design
**Ask:** Add multiple parallel connections between the same endpoints, each with
its own capacity. What identities and APIs must change?
**Listen for:** Parser currently rejects duplicates; adjacency and frozenset
indexes collapse endpoint pairs. Need link IDs, route edge selection, output
labels, capacity counters and replay/renderer changes. Hub-only routes become
ambiguous about which resource was used.
**Probe:** Would summing capacities preserve different restricted travel policies?

### GR-A03 — Advanced · abstraction
**Ask:** Why store blocked hubs in Graph instead of deleting them during parsing?
**Listen for:** Preserve the input model and visual representation; traversal
legality belongs to routing/simulation validation. Deleting can obscure input
errors or make visualization incomplete. Either design needs an explicit contract.
**Probe:** If zones become dynamically blocked, which design is easier to extend and why?
