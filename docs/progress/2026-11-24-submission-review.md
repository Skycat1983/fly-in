# Submission review and edge cases — 2026-11-24

## Goal and subject review

Review the implementation against Fly-in version 1.6, expand edge-case coverage,
and prepare the root README and demonstration. The subject requires Python
3.10+, type checks and flake8, an object-oriented implementation without graph
libraries, valid simultaneous movement, visual feedback, and the specified
README sections and opening line.

## Findings and changes

- A valid swap between two full hubs was rejected even with connection capacity
  two. The old sequential acceptance loop could not see either departure freeing
  space. The scheduler now projects all moves, removes conflicting optional
  proposals, and recomputes occupancy and link use. Required restricted arrivals
  are protected. Removing a departure can invalidate an incoming move, so counts
  must be recomputed until the remaining proposals fit.
- Non-positive drone counts now report the source line at record parsing time.
  An unmatched closing bracket before a metadata block is rejected on its own
  line rather than becoming part of a hub name.
- Custom color strings now produce a stable ANSI approximation. This follows
  the subject's allowance for arbitrary single-word color names while retaining
  visual feedback for configured colors.
- Direct MapDefinition imports from the parse package resolve strict mypy's
  implicit re-export warnings. Learning questions moved from production code
  into questions.md; explanatory comments remain near the relevant operations.
- The root README describes setup, example input and output, algorithm choices,
  simultaneous scheduling, complexity, visualization, resources, and AI use.
  `.venv/` is ignored so the documented setup does not add dependencies to Git.

## Evidence

The suite contains 67 passing tests, with parameterized cases covering malformed
records, duplicates and missing records, forward references, endpoint capacity
exceptions, CLI usage/file/encoding/unreachable errors, opposing traffic,
restricted destination contention, and fallback after a deadlocked spread plan.
Benchmark tests now persist the required-target, optional-reference, and invalid
schedule exit-status checks. A custom-color regression checks visual feedback.

Both mandatory lint and strict lint pass. Independent replay also accepted
schedules for 200 additional seeded generated maps with varying topology, fleet
sizes, zone types, and capacities. This was a supplementary local experiment;
it is not a proof of correctness or part of the committed test suite.

All supplied benchmark turn counts remain unchanged: easy 4/4/4, medium 8/15/7,
hard 13/16/26, optional challenger 55. Every required target passes. The fork and
restricted-input CLI examples match their expected output. Terminal playback of
the restricted example displays the connection turn and mandatory next arrival.

## Submission decisions and preparation

The README author is helaouta, matching the author line in the learner's
existing A-Maze-ing project. The existing package, test, and documentation
structure is retained; the learner requested a dedicated directory for the
learning material. Chapter X of the subject says to place all files at the
repository root. This literal wording and the retained modular layout should
be discussed during submission review; the documentation does not claim that
the layout satisfies a strict flat-file interpretation.

The [learning guide](../learning/README.md) now provides a build roadmap and
17 concept/rehearsal lessons, covering Python foundations through independent
validation, terminal display, complexity, tooling, and oral explanation. Each
lesson includes worked examples, source pointers, talking points, and exercises
with answers. It complements the short presentation notes rather than replacing
them.

Documentation checks confirmed that local links resolve, all 18 Python code
blocks parse, and the self-contained container/pattern examples execute. The
documented pdb sequence was exercised against a restricted transition, and
the fork and restricted CLI outputs match their lesson traces. The full suite,
mandatory/strict lint, and benchmarks passed again before publication.

Core behavior is implemented in classes, with small syntax/formatting helpers
as functions. The learner should be ready to explain these boundaries during
the subject's object-oriented design review. Peer review and the learner's
ability to explain and modify the code remain human preparation steps.

The optional challenger still exceeds its reference. Route enumeration and
fleet assignment remain heuristics, and the scheduler's pruning policy is not
a proof of a maximum-throughput schedule. Future optimization should preserve
independent replay checks.
