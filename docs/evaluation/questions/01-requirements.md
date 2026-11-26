# REQ Requirements and architectural reasoning

Read: [sheet](../../../fly-in-evaluation.md), [main.py](../../../main.py),
[learning 01](../../learning/01-requirements.md). Evaluation links: Basics,
Work submission, Simple scenarios, Algorithm explanation. Use these cards to
establish the learner's vocabulary before tracing code. Criteria below are
examiner notes; ask the prompt before revealing them.

### REQ-E01 — Easy · theory
**Ask:** What is the difference between a route and a schedule in this project?
**Listen for:** A route is an ordered plan of hubs. A schedule gives accepted
movements by turn and includes competition-induced waiting. The same route can
produce different schedules for different fleet sizes/capacities.
**Probe:** Could the route stay unchanged while completion time doubles?

### REQ-E02 — Easy · rules
**Ask:** Which hub types change movement time, and which metadata changes capacity?
**Listen for:** Normal/priority cost one, restricted two, blocked inaccessible;
max_drones and max_link_capacity limit resources. Coordinates are not weights.
**Probe:** Does doubling max_drones make a restricted entry take one turn?

### REQ-E03 — Easy · evidence
**Ask:** What can a passing test suite tell us about readiness for the defense?
**Listen for:** Evidence for exercised cases, not proof for all maps or the
learner's understanding. Presence, official repository, explanation, and live
modification cannot be certified by unit tests.
**Probe:** Which item must you personally perform within ten minutes?

### REQ-M01 — Medium · trace
**Ask:** Trace one map from CLI input to printed movements, naming each boundary.
**Listen for:** InputParser/RecordParser → MapDefinition → Graph → RouteFinder
→ FleetPlanner trial simulations → chosen lines → plain output or renderer.
ScheduleValidator is used by tests/benchmarks, not normal CLI playback.
**Probe:** Where does the decision to make a drone wait belong?

### REQ-M02 — Medium · specification comparison
**Ask:** Why can make benchmark pass while the evaluation's margin checkbox is No?
**Listen for:** Different tables: legacy circular-loop target 15 versus sheet
margin 13; actual 15. The command evaluates its own targets. The sheet explicitly
makes speed non-failing. Avoid claiming the code or test is necessarily broken.
**Probe:** What other optimum differs from our older notes? Expect challenger 43
in the sheet versus the older informational reference 45.

### REQ-M03 — Medium · mutation
**Ask:** Suppose we print “Starting simulation” to stdout before every schedule.
Which requirement could that break even though movements are unchanged?
**Listen for:** Default stdout has one movement-only line per turn; an extra
line is not a valid turn. Debug text belongs on stderr or an explicit alternate
presentation mode. Existing exact CLI-output assertions should catch it.
**Probe:** Would appending the message after delivery be harmless?

### REQ-A01 — Advanced · invariants
**Ask:** Define the boundary at which hub occupancy must fit, and explain why
checking only turn-start occupancy gives the wrong result.
**Listen for:** Final projected turn occupancy includes simultaneous departures
and arrivals; restricted reservations add future commitments. A capacity-two
link permits two capacity-one hubs to swap occupants. A sequential current-state
check can reject both legal moves.
**Probe:** Separate physical occupancy from reserved space in your explanation.

### REQ-A02 — Advanced · design change
**Ask:** If we allowed drones to return from the end hub, which contracts change?
**Listen for:** End-as-delivered semantics, termination, Drone proposal logic,
validator no-move-after-delivery guard, planner objective, renderer counts, and
output tests. This is a requirement change, not merely another connection.
**Probe:** What becomes the explicit definition of a completed mission?

### REQ-A03 — Advanced · submission review
**Ask:** The code passes locally and is pushed to GitHub. What prevents you from
claiming the submission is ready for every stop condition?
**Listen for:** Sheet names Vogsphere; its revision was not checked. “Only
requested files” and root-placement wording need scope agreement. OOP and
explanation require review. A clean local tree is not evidence about another
remote. Do not publish or delete files automatically to resolve this.
**Probe:** Propose a read-only verification sequence and a separate preparation plan.
