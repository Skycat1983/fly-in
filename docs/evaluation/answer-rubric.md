# Assess reasoning and help it improve

This guide calibrates the local 0–3 practice scale in
[EXAMINER.md](EXAMINER.md). It is not the official grading rubric and does not
assign the learner a result before hearing an answer. Use the question's actual
scope: an easy definition does not require a proof, implementation plan, and
benchmark. In strict rehearsal, keep coaching until the debrief.

## What a complete explanation contains

For a medium or advanced implementation question, look for a connected chain:

1. **Contract:** What is this component required to consume and produce?
2. **State:** Which values represent the relevant facts, and who owns them?
3. **Transition:** Which operation changes or derives those values, and when?
4. **Invariant:** What must remain true, including a boundary case?
5. **Evidence:** Which example, assertion, trace, or argument supports the claim?
6. **Limit:** What does that evidence not establish?

This is a thinking aid, not a script to recite. A correct three-sentence answer
can be stronger than two minutes of unrelated terminology. Accept the learner's
own naming when the meaning is unambiguous, then connect it to the source symbol.

## Calibration example 1: simultaneous occupancy

**Question:** Why can a drone enter a capacity-one hub while another leaves in
the same turn, and what happens if the departure is rejected?

**0 example:** “It cannot; capacity one means only one drone may use the hub
during an entire turn.” The central timing model is wrong. Clarify that the
question concerns simultaneous accepted movements, not serial events.

**1 example:** “We move the first drone out before moving the second one in.”
It notices freed space but describes processing order as the safety mechanism.
Ask whether swapping proposal order should change a legal simultaneous swap.

**2 example:** “The scheduler subtracts departures and adds arrivals before
applying the moves. If a departure is removed, its source is occupied again.”
The core mechanism is right. If prompted to mention recomputation, record the
hint rather than calling the whole answer unaided.

**3 example:** “The tentative accepted set defines projected occupancy. For a
normal hub, one current occupant minus its departure plus a new arrival leaves
one. If that departure is pruned, the next projection restores the occupant,
so the incoming move may also be pruned. WT-05 exposes that chain; independent
replay checks the final schedule. This establishes feasibility of a returned
set, not optimality.” This connects mechanism, counterexample, and limit.

**Remediation:** Read [scheduling](../learning/09-scheduling.md), then attempt
WT-04 and WT-05 with changed IDs. Do not simply repeat the same memorized table.

## Calibration example 2: route quality versus fleet quality

**Question:** If Dijkstra finds a shortest route, why compare fleet schedules?

**0 example:** “Dijkstra finds the smallest number of turns for all drones.”
It conflates a one-route objective with shared-resource scheduling.

**1 example:** “Different paths might be faster.” Ask faster for whom, and
which resource prevents everyone from moving along the best path immediately.

**2 example:** “A shortest individual route can bottleneck a fleet. The planner
tries sharing one route and distributing drones over candidates, then compares
completion turns.” Correct; ask how it handles a failed spread or equal times.

**3 example:** Add that round-robin assignment is bounded by the discovered
candidates, the candidate method excludes individual best-route edges rather
than enumerating all paths, and the chosen valid trial is the shorter of two
observed schedules. A small fork is evidence for the benefit, not a proof of
global optimality. A strong experiment measures both replay validity and time.

**Remediation:** Read [fleet planning](../learning/10-fleet-planning.md); compare
the shared and spread plans on the fork. Then consider unequal route capacities
to explain why round robin can waste throughput.

## Calibration example 3: independent validation

**Question:** Does a passing replay validator prove the simulator is correct?

**0 example:** “Yes, the validator guarantees every possible map works.”
That turns finite observations into a universal claim.

**1 example:** “No, tests cannot prove things.” This is too vague to guide
engineering. Ask which rule is checked, which assumptions are shared, and
what additional test would increase confidence.

**2 example:** “It reconstructs positions from emitted tokens and checks rules
without calling the simulator. Passing means this schedule obeyed the checks,
not that all possible runs are correct.” Correct, with scope stated.

**3 example:** Add that parser models and movement-token parsing are shared
assumptions; validator defects are possible. Deliberate invalid schedules test
the checker itself. Small exhaustive cases can provide an additional oracle.
The checker verifies validity, not the sheet's optimum or the learner's ability
to implement the live task. Give a concrete negative case such as MUT-08/09.

**Remediation:** Read [testing](../learning/12-testing.md). Have the learner
invent one invalid schedule per rule and explain why unrelated rules do not
mask the targeted failure.

## Common misconceptions and transfer questions

| Misconception | Corrective distinction | Fresh question after explanation |
| --- | --- | --- |
| frozen means deeply immutable | Field reassignment is frozen; nested dictionaries may still mutate | Can HubMetadata.extra change without replacing its field? |
| A type hint checks input at runtime | Runtime parsing and validation enforce external-data rules | What happens if a direct constructor bypasses InputParser? |
| Coordinates determine travel cost | Zone entry determines current cost | Would moving a hub's coordinates change the route? |
| Bidirectional links have equal directional cost | Entering different destination zones can cost differently | Compare normal→restricted with restricted→normal |
| Priority means zero time | Priority costs one; preference breaks equal-time ties | Can one extra priority hub justify an extra turn? |
| Route index alone tells physical location | Pending transit and location are also needed | Where is a drone with index zero and a pending target? |
| No printed token means delivered | The drone may be waiting | Which stored state distinguishes waiting from delivered? |
| Link usage means drones ending on links | Normal moves use links. Restricted arrivals free them | Compute LC-01's first two link counts |
| Renderer is the scheduler | Renderer replays selected lines | Can changing delay change completion turns? |
| Green benchmark means every sheet item passes | Old thresholds differ; human demonstrations remain | Explain circular-loop evidence without inventing a grade |
| A deterministic heuristic is optimal | Reproducible choices need not minimize completion time | Use WT-05 to show a larger feasible move subset |
| Passing lint proves good design | Lint/type checks establish narrower properties | Which architectural defect could still pass both? |

## Assess a proposed change

For “how would we add X?” require explicit semantics before architecture. For
capacity usage, ask whether the count means physical occupants, pending
reservations, or moves using a link. Then identify where enough information
exists, how the result reaches the user, and which old contract is preserved.
Compare a minimal ten-minute solution with a broader reusable event model;
do not reject a small correct solution merely for lacking an elaborate design.

Ask for one happy path, one boundary case, and one regression specific to the
change. For three-turn transit, an example is normal movement unchanged,
arrival on exactly the third turn, and no premature reuse of a committed slot.
For quoted metadata values, discuss tokenization and errors before promising
that replacing split with another string method solves the entire grammar.

## Debrief without inventing mastery

Report what the learner actually did: “Explained proposal/application separation
unaided; needed a hint to count required arrivals; has not yet demonstrated the
usage-display implementation.” Choose two or three concrete next exercises.
Record an unattempted advanced topic as unassessed, not failed. Retest a weak
concept with changed input after other topics, then in a later session if the
learner requests one. The [session template](session-template.md) stores this
evidence only when the learner asks to save it.
