# Understand complexity memory and optimization

Prerequisite: [terminal rendering](14-rendering.md).

Complexity describes how work or memory grows as an input grows. It helps
answer questions such as “What becomes expensive with a thousand drones?”
It does not predict an exact number of seconds on your computer.

## Start with the variables

| Symbol | Meaning |
| --- | --- |
| V | Number of hubs, or vertices |
| E | Number of connections, or edges |
| D | Number of drones |
| L | Number of links in the best route |
| K | Number of returned candidate routes |
| T | Number of simulation turns |

Keep these separate. A small graph can contain a huge fleet. A large graph
can contain only one drone. Saying everything is “O(n)” hides which input
actually drives a cost.

## Read Big O from simple examples

O(1) means bounded work independent of input size under the stated model.
Dictionary lookups are usually analyzed as average O(1); this is not a promise
that hashing and comparing arbitrary long strings take no work.

O(V) means work proportional to hubs: visiting each hub once. O(V²) often
appears when checking every pair of hubs. Doubling V can roughly quadruple
that work. O(log V) grows much more slowly: doubling V adds roughly one level
to a binary tree. A binary heap insertion or removal takes logarithmic work
in its number of entries.

Big O ignores constant factors and lower-order terms when describing growth.
An O(V) operation can still be slower on a tiny input than another algorithm
with a worse asymptotic bound. Measure actual cases as well as reasoning about
large inputs.

## Cost of graph construction and one route search

Graph construction visits hubs and connections, storing two adjacency entries
per undirected link: O(V + E) work and storage.

Dijkstra examines reachable hubs and their adjacency, and uses a heap to order
queued states. A common bound for this simple graph is O((V + E) log V).
The expression says that vertex/edge processing is multiplied by logarithmic
queue work; it does not mean “square the number of hubs.”

The implementation can leave older states in the heap after improvements,
rather than updating entries in place. A conservative auxiliary storage bound
is O(V + E), including queued entries, in addition to the graph. The distance,
priority, predecessor, and visited structures each use O(V) space.

This analysis treats names and numeric values as bounded-size keys. Very long
names and very large integers add their own hashing/comparison costs.

## Candidate discovery repeats search

The finder runs one best-route search, then up to L alternative searches,
one per best-route link. Route discovery therefore has a search term of:

```text
O((L + 1) × (V + E) log V)
```

There is also route reconstruction, deduplication, and sorting. At most L
alternative discoveries occur; each route can contain O(V) names. Storing all
those alternatives before truncation can take O(LV) references. Sorting can
also compare route tuples when scores tie, so full costs depend on route
length as well as candidate count.

`max_paths=3` caps returned routes, not all discovery work or temporary storage.
A future finder could use a different bounded enumeration strategy if this
becomes expensive on long routes.

## Cost of one simulated turn

There are at most D proposals. Sorting them costs O(D log D). A conflict-free
projection needs roughly O(D) work. In the worst case, the scheduler removes
one conflicting proposal per pass and recomputes counts up to D times:
O(D² + D log D) per turn, or O(D²) when considering the dominant growth term.

Over T turns, the bound multiplies by T. The two-plan fleet comparison runs
at most two simulations, a constant multiplier. Their completion times may
differ, so a precise accounting uses each trial's own turn count.

Output contains at most D movement tokens per turn. Retaining a schedule costs
O(TD) tokens, plus their text lengths. The planner can hold both trial results
while comparing them. Drone state uses O(D) objects, and route assignments
mostly reference candidate lists rather than copying all route contents.

## Rendering and memory tradeoffs

The renderer scans drone positions for each hub while drawing a frame, giving
an O(VD) term per frame. It also formats transit entries and text. Its replay
state is O(D), but it receives the already stored schedule. Playback delay is
wall-clock waiting for a human; it does not count toward simulated turns.

Routes are discovered once per CLI run and reused by both fleet trials.
Search state resets between searches. There is no disk cache or cache shared
across program runs. Reusing a route list is different from caching every
possible graph query.

## Optimize using evidence

First find a measured bottleneck. More routes may improve delivery throughput
but increase search work. Faster code may leave the same number of simulation
turns. Better assignment can reduce turns while requiring more computation.
These are different optimization targets.

Keep correctness checks when comparing strategies. A low turn count caused by
skipping restricted transit is a bug, not an optimization.

## Say it aloud

- “V and D represent different dimensions of growth.”
- “Candidate discovery repeats Dijkstra; the returned limit does not bound all
  its internal work.”
- “Simulated completion time and program execution time are different metrics.”
- “Storing schedules simplifies comparison and replay, at a memory cost.”

## Try it

If D doubles while the number of turns stays fixed, how can the worst-case
conflict-pruning work change? What part of the system does not necessarily grow?

**Check your answer:** the quadratic part can grow by roughly four times.
Route search depends on the graph, so its work need not increase when only
the fleet size changes. Actual turn count may also grow because of capacity.

Next: [Python patterns and tools](16-python-and-tools.md).
