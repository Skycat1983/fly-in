# Graphs adjacency and movement weights

Prerequisite: [parsing](04-parsing.md).

A graph represents entities and relationships. A vertex, also called a node,
is an entity. An edge is a relationship between two vertices. Here a Hub is a
vertex and a Connection is an edge. A hub's name identifies it; its coordinates
and zone metadata are properties, not its identity.

## Why an adjacency dictionary

Suppose the map contains links `start-a`, `start-b`, and `a-goal`.
Conceptually, adjacency looks like this:

```text
start: a, b
a: start, goal
b: start
goal: a
```

The actual graph stores Connection objects inside nested dictionaries:

```python
# Illustrative shape; link objects already exist in the real graph.
adjacency_by_name = {
    "start": {"a": start_a, "b": start_b},
    "a": {"start": start_a, "goal": a_goal},
}
```

The snippet shows structure, not a complete runnable graph. Both directions
reference the same Connection. Consequently, capacity belongs to one shared
undirected link, not separate forward and backward channels.

`get_hub(name)` retrieves the Hub. `get_neighbours(name)` retrieves adjacent
Hub objects. `get_connection(a, b)` retrieves their Connection. Indexing avoids
scanning every input connection each time a drone proposes a move.

An adjacency matrix would reserve a cell for every pair of hubs, even when most
pairs are not connected. The dictionary representation suits these sparse
maps: it stores actual relationships and isolated hubs without a V-by-V table.

## Undirected connectivity does not imply symmetric travel cost

Connections are bidirectional, but cost depends on the destination:

```text
normal_a ↔ restricted_b
```

Travel from `normal_a` to `restricted_b` costs two turns. Travel back to
`normal_a` costs one. The physical link is shared, while each traversal's
weight is determined by where it ends.

This distinction matters when implementing `find_shortest_path`. Looking only
at the source zone would assign the wrong cost. Looking at coordinate distance
would solve a different problem entirely.

## Connectivity and reachability

A neighbor is directly connected. A reachable hub can be found through a
sequence of valid movements. A disconnected graph may have several groups of
hubs. Blocked hubs can also make the destination unreachable even when raw
connections appear to form a path.

The graph index retains blocked hubs because they are part of the map. The
route finder decides they cannot be entered. Storing the topology and deciding
legal traversal are separate responsibilities.

The parser rejects duplicate links using order-independent endpoint pairs.
The graph therefore does not need to decide which of two contradictory
`a-b` definitions to keep.

## Read the code

Read [graph.py](../../graph.py). Trace the constructor's two assignments for
one connection. Confirm that `get_connection("a", "b")` and the reverse
lookup return the same object for a map containing that link.

## Say it aloud

- “The adjacency dictionary answers what is directly connected.”
- “Both directions share one link capacity.”
- “The graph is undirected, but entry costs can differ by direction.”
- “Coordinates do not create edges; only connection records do.”

## Try it

Two hubs share coordinates but have different names. Are they automatically
connected? If a normal hub and a restricted hub are connected, is the round
trip one, two, three, or four movement turns?

**Check your answer:** shared coordinates do not create a connection. The
round trip costs three turns: two into restricted, one back into normal,
assuming capacity is available and neither endpoint is a delivery stop.

Build checkpoint: inspect neighbors and reverse link lookup on the simple fork.
Next: [Dijkstra and heaps](06-dijkstra.md).
