# PRI Multi-criterion route preference

Read: [route_finder.py](../../../route_finder.py),
[learning 11](../../learning/11-priority.md), [route tests](../../../tests/test_route_finder.py).
Evaluation links: Movement costs, Algorithm explanation. The current policy
maximizes priority entries only among equal-time routes, not across fleet plans.

### PRI-E01 — Easy · score
**Ask:** Why is priority_count negated in the score?
**Listen for:** Min ordering prefers smaller values; a larger count becomes
smaller after negation. Travel time remains the first tuple element. Priority
still costs one actual turn to enter.
**Probe:** Compare (3,-2), (3,-1), and (2,0).

### PRI-E02 — Easy · state
**Ask:** What does priority_counts[name] store, and does it include the starting hub?
**Listen for:** Priority entries on the best discovered score to that hub.
Start initializes to zero because the route does not enter it. Counts reset
per search along with distances/predecessors/visited.
**Probe:** Why not reuse the count from a previous excluded-edge search?

### PRI-E03 — Easy · testing
**Ask:** Why test a priority branch named z against a normal branch named a?
**Listen for:** Demonstrate priority beats incidental alphabetic heap order.
Swap names and retain the same behavioral preference. Use equal travel times
so shorter-path behavior cannot mask a missing priority rule.
**Probe:** Does the supplied priority puzzle alone prove equal-cost preference?

### PRI-M01 — Medium · mutation
**Ask:** Replace (time, -count) with time - count. What objective changes?
**Listen for:** Combining quantities allows enough priority visits to outweigh
an extra travel turn. Give (time3,count2) versus (time2,count0): subtraction
chooses the slower route. Lexicographic time-first policy prevents that.
**Probe:** What user requirement would justify the new tradeoff instead?

### PRI-M02 — Medium · consistency
**Ask:** Add priority to heap ordering but leave relaxation comparing distance only.
Why is that an incomplete implementation?
**Listen for:** The intended best-score contract must cover time and preference
consistently. An equal-time improvement would otherwise be ignored in a more
general weighted model. Here destination-specific entry scores may make first
discovery already best; demand a witness before asserting an observed defect.
Consistency is still valuable for correctness reasoning and future extensions.
**Probe:** Why also sort alternatives by the preference before truncation?

### PRI-M03 — Medium · expression trace
**Ask:** Explain -negative_priority_count + int(zone is ZoneKind.PRIORITY).
**Listen for:** Convert stored negative count back to nonnegative then add one
for entering priority or zero otherwise. Enum identity checks a specific member.
The result is negated again when constructing queue/score keys.
**Probe:** What error would adding negative_priority_count directly cause over several visits?

### PRI-A01 — Advanced · correctness
**Ask:** Why can a negative secondary field coexist with Dijkstra's settled-state argument?
**Listen for:** Every extension strictly increases primary travel time; therefore
full lexicographic score grows despite decreasing secondary count. No beneficial
priority cycle can reduce primary cost. This is not permission for negative
travel edges or zero-cost reward cycles.
**Probe:** Analyze a hypothetical zero-time priority loop.

### PRI-A02 — Advanced · change design
**Ask:** Prefer fewer restricted hubs after time and priority ties. Outline a safe change.
**Listen for:** Define score (time,-priority,restricted_count), track all components,
update initialization/relaxation/heap/candidate sorting and deterministic final
tie-break. Keep movement costs unchanged; add equal-time tests isolating the
third criterion and verify old priorities still dominate.
**Probe:** Would changing only the sorting key in FleetPlanner accomplish this?

### PRI-A03 — Advanced · scope
**Ask:** Does selecting priority-rich routes guarantee the fleet schedule uses
maximum total priority visits at its best completion time?
**Listen for:** No. FleetPlanner compares only two assignments by turns and
prefers shared on a tie. Candidate discovery is bounded; no fleet-wide secondary
optimization exists. Distinguish route-level optimum from global scheduling.
**Probe:** How would you define and measure a fleet-wide secondary objective?
