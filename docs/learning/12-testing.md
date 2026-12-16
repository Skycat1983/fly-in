# Test behavior and independently replay schedules

Prerequisite: [priority preference](11-priority.md).

A test is an executable claim about behavior. Good tests are useful when the
implementation changes: they catch a broken rule without depending on exactly
how the code currently enforces it.

## Three layers of evidence

**Focused tests** isolate behavior: reversed connection lookup, restricted
arrival, malformed metadata, or priority ties. Their small inputs make failures
easy to diagnose.

**Integration tests** connect components: parse a map, find routes, schedule
all drones, and inspect CLI output or replay its schedule.

**Benchmarks** measure completion turns on supplied inputs after validating
the schedules. A benchmark is not a substitute for correctness tests.

The suite uses `unittest.TestCase`, assertions such as `assertEqual`, and
`assertRaisesRegex` for expected failures. `subTest` gives each case in a loop
its own failure context. Several tests contain multiple subcases, so the suite
exercises more inputs than the reported test count.

## Why a second implementation of replay checks helps

If a simulator checks its own private state with the same helper that created
that state, the same mistake can appear in both the behavior and the test.
`ScheduleValidator` instead reads the map plus the printed lines. It does not
call `_choose_moves` or inspect live Drone instances.

It begins with every drone at start. For each turn it:

1. Parses each movement token and rejects unknown or repeated drone IDs.
2. Interprets moves from the previous positions and pending transit state.
3. Builds next positions and pending destinations without mutating the old
   dictionaries while reading the line.
4. Counts connection use and final hub occupancy; checks required arrivals.
5. Commits the next state after the turn passes.
6. Requires every drone to be delivered when the output ends.

The shared token parser is a deliberate common boundary. Both consumers should
read the same syntax. Movement and capacity validation are independent from
the simulator, but parser bugs can still affect both. Independence is a useful
degree of separation, not a claim of mathematical proof.

## Invalid examples matter

A validator that accepts every schedule would pass all tests containing only
valid schedules. Negative tests deliberately submit hub overflow, link overflow,
skipped transit, delayed arrival, and incomplete delivery.

For a restricted route, the line `D1-restricted` at turn one is invalid even
though the hub is adjacent. The mandatory intermediate connection state is
missing. A good error identifies the violated rule rather than merely reporting
an unexpected final count.

## Mocks and captured output

`patch("sys.argv", ...)` supplies CLI arguments without starting another
process. `StringIO` captures stdout or stderr as text. Patching `time.sleep`
lets animation tests run quickly and check the requested delay.

Mocks should replace environmental effects, not remove the behavior being
verified. If testing capacity handling, mocking `_choose_moves` would hide the
interesting part. In benchmark status tests, replacing schedule output is
appropriate because the question is whether invalid output causes failure.

Temporary directories keep parser fixtures isolated and clean them up even
when a test fails. Negative CLI cases verify a nonzero status, useful stderr,
and no partial movement output.

## Regression and benchmark contracts

A regression test records a previously failing behavior, such as the valid
capacity-two swap. The desired behavior is asserted before or alongside the
fix so it cannot quietly disappear later.

`make benchmark` fails for invalid output, input errors, or a missed required
map target. The optional challenger is still validated, but exceeding its
reference alone does not fail the command. Tests explicitly cover all three
status behaviors.

## Say it aloud

- “I test both valid examples and deliberately invalid examples.”
- “Independent replay checks the public output rather than trusting simulation
  internals.”
- “A passing benchmark measures these maps; it does not prove all maps optimal.”

## Try it

What is missing from a test that only checks `len(lines) == 4`?

**Check your answer:** it could accept four lines of illegal or incomplete
movement. Replay validity and assert the relevant behavior in addition to
checking the count.

Read [validator](../../schedule_validator.py),
[edge tests](../../tests/test_edge_cases.py), and
[benchmark tests](../../tests/test_benchmark.py).
Next: [the CLI](13-cli.md).
