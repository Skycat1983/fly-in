# VAL Independent replay test design and evidence

Read: [schedule_validator.py](../../../schedule_validator.py),
[tests](../../../tests/test_schedule_validator.py), [learning 12](../../learning/12-testing.md).
Evaluation links: Maps solved correctly, Parser errors, capacities, termination,
Edge cases. Coverage includes fixtures, mocks, regressions, and benchmark tests.

### VAL-E01 — Easy · independence
**Ask:** Why replay printed output instead of asking Simulator whether it behaved correctly?
**Listen for:** Independent reconstruction from map and tokens can catch state/output
bugs without calling scheduler internals. Shared token syntax is intentional,
but reduces independence for parser bugs; it is not a correctness proof.
**Probe:** What inputs does ScheduleValidator need?

### VAL-E02 — Easy · negative tests
**Ask:** Why must a validator have tests that feed it invalid schedules?
**Listen for:** A checker accepting everything would pass only-positive tests.
Need known overflow, illegal adjacency, skipped/delayed transit, duplicate moves,
unknown IDs, incomplete delivery and post-delivery output cases as appropriate.
**Probe:** Give one malformed schedule the restricted fixture should reject.

### VAL-E03 — Easy · test vocabulary
**Ask:** Distinguish a focused test, integration test, regression test, and benchmark.
**Listen for:** Isolated behavior; connected components; persistent example of
previous bug; measured performance under stated conditions. Categories overlap.
A short line count alone does not prove legality.
**Probe:** Which category best describes the capacity-two swap test?

### VAL-M01 — Medium · replay trace
**Ask:** Why keep positions/next_positions and pending/next_pending during one turn?
**Listen for:** Interpret all tokens from the same old state, build next state,
validate counts, then commit. A failed turn should not silently become the
accepted state. Shallow dictionary copies suffice because values are replaced,
not mutating Hub objects.
**Probe:** What changes if you process a token twice for the same ID?

### VAL-M02 — Medium · mutation
**Ask:** Remove the seen-set duplicate-drone guard. Is final occupancy checking enough?
**Listen for:** No; one ID can appear twice, and overwritten next-position entries
may hide repeated movement while link counters accumulate differently. Output
protocol allows at most one movement per drone per turn. Construct a same-ID
repeated normal token where other checks need not catch the violation.
**Probe:** Why might a duplicate restricted token fail for a different reason?

### VAL-M03 — Medium · mocking
**Ask:** When is mocking choose_schedule useful, and when would it invalidate a test?
**Listen for:** Useful to inject invalid output to test benchmark exit status;
not useful to prove real planning or capacity behavior. Patch environment effects
such as argv, streams, sleep; keep the behavior under test real.
**Probe:** Why are temporary directories preferable to editing supplied maps in parser tests?

### VAL-A01 — Advanced · test gap analysis
**Ask:** All bundled maps pass. Propose an unseen-map test that specifically attacks
our concurrency assumptions and a way to judge its result.
**Listen for:** Minimal opposing swap, merge with canceled departure, competing
restricted destinations, or shared link directions; specify exact capacities,
expected outcome, and independent replay. Random generation is supplementary,
not a substitute for an understandable witness.
**Probe:** What prevents a generated invalid input from being mistaken for a scheduler bug?

### VAL-A02 — Advanced · mutation
**Ask:** Remove the validator's final all-delivered check. Which schedule can now
pass all turn-level checks but still be wrong?
**Listen for:** A valid prefix ending before completion, or empty output with drones
still at start. Individual turns can be legal while the mission is incomplete.
Existing partial-output regression should fail under mutation.
**Probe:** Why does validating only the last printed destination also fall short?

### VAL-A03 — Advanced · design extension
**Ask:** How would you add property-based or exhaustive tests for tiny maps without
using the scheduler itself as the expected-answer oracle?
**Listen for:** Generate constrained valid maps; independent state-transition
enumeration or replay/invariants; compare small optimal makespans when exhaustive
search is feasible. Seed/reduce failing inputs, distinguish valid-but-slower
from invalid, and document graph/time bounds.
**Probe:** Which shared parsing assumptions could still produce correlated mistakes?
