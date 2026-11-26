# PERF Complexity experiments and evaluation thresholds

Read: [benchmark.py](../../../benchmark.py), [audit](../audit.md),
[learning 15](../../learning/15-complexity.md). Evaluation links: Algorithm explanation,
Maps solved correctly, Margin, Exact optimum, Challenger. Keep observed counts,
sheet criteria, theoretical bounds, and proven optima separate.

### PERF-E01 — Easy · vocabulary
**Ask:** What are V, E, D, L and T, and why not call all of them n?
**Listen for:** Hubs, connections, drones, best-route links, and turns. Different
input dimensions drive different stages; fleet growth need not enlarge the graph.
A complexity statement must specify the variable.
**Probe:** Can a two-hub graph still have a huge output?

### PERF-E02 — Easy · two times
**Ask:** Distinguish execution time, simulated completion turns, and visual delay.
**Listen for:** CPU/wall time to plan; discrete movement objective; playback pacing.
Faster code can return same schedule, better planning can use more CPU but fewer
turns, delay changes neither movement legality nor planned makespan.
**Probe:** What should an optimizer report to avoid confusing these metrics?

### PERF-E03 — Easy · current results
**Ask:** Which required map misses the sheet's +25% margin, and is that a stop condition?
**Listen for:** Circular loop15 versus ceiling13; no, sheet explicitly makes speed
non-failing and says it does not affect grade. Exact-optimum also misses priority
puzzle7 versus6. Challenger bonus55 versus43 not met.
**Probe:** Why does our existing benchmark still print PASS for circular loop?

### PERF-M01 — Medium · search cost
**Ask:** Explain O((V+E) log V), then account for candidate discovery.
**Listen for:** Heap-based graph search with vertex/edge processing; at most L+1
searches plus reconstruction/dedup/sorting. max_paths caps output, not all trials.
State average dictionary/key assumptions and extra storage for retained alternatives.
**Probe:** Why can a small returned list still require considerable work?

### PERF-M02 — Medium · scheduling cost
**Ask:** Why can one turn's conflict selection be quadratic in D?
**Listen for:** Sort D proposals, then up to D removal/reprojection passes each
scanning O(D) state. Worst-case O(D²+DlogD), often one projection on conflict-free
turns. Multiply by actual T and trial count; do not confuse bound with measurement.
**Probe:** Which part changes if only V grows with D fixed?

### PERF-M03 — Medium · memory
**Ask:** Where do we retain data proportional to the entire schedule rather than
only one turn?
**Listen for:** Simulator turn_lines and both trial results during comparison;
renderer consumes completed list. O(TD) tokens upper bound plus string lengths,
map/routes/state. Route assignment references shared lists rather than necessarily
copying a route per drone.
**Probe:** What architectural choice would be needed to stream only the selected plan?

### PERF-A01 — Advanced · experiment design
**Ask:** Propose a fair experiment to improve circular loop without breaking other maps.
**Listen for:** Record baseline counts/runtime/validity; vary one candidate or
assignment policy; replay every result; compare across all required maps;
include limits and deterministic settings. No changing capacity semantics merely
to hit a target or relabeling the benchmark threshold as an optimization.
**Probe:** What evidence would make you reject a lower-turn result?

### PERF-A02 — Advanced · optimality
**Ask:** Does matching the sheet's optimum prove our algorithm is optimal in general?
**Listen for:** No; matches on finite cases under supplied criteria. Could prove
small-map optimum with exhaustive/time-expanded search or lower bounds, but
current bounded heuristic has no global guarantee. Validate purported optimum
schedules independently before comparing.
**Probe:** Name a useful lower bound without asserting it is always tight.

### PERF-A03 — Advanced · alternative design
**Ask:** Discuss a time-expanded network or multi-agent search as a replacement
for two-plan simulation. What benefits and costs would you expect?
**Listen for:** Encode time, capacities, waits, transit durations/occupancy;
search feasibility by horizon/optimize flow under carefully specified rules.
State explosion/memory/complexity and modeling subtleties; not drop-in static
shortest path. Subject forbids graph-logic libraries, so implementation constraints
still apply.
**Probe:** How would you represent a restricted link spanning two turns?
