# Evaluation evidence and remote practice pack

## Goal

Compare the implementation with the newly supplied evaluation sheet and provide
a thorough curriculum for a repository-aware voice examiner.

## Findings and decisions

The core checks support the tested functional requirements. The new sheet's
performance criteria differ from the older benchmark targets: circular loop
misses its margin, loop and priority puzzle miss exact optimum, and challenger
misses 43 turns. The sheet says speed is non-failing. Human explanation, live
coding, official repository contents, and permitted file scope remain separate
review items. See the [audit](../evaluation/audit.md) for precise evidence.

Keep explanations in the existing learning course and place interactive
assessment in [docs/evaluation](../evaluation/README.md). The pack contains
144 tiered cards covering every production module, eleven build stages, six
worked traces, twelve mutation cases, examiner/session guidance, an answer
rubric, and live-coding exercises. Answers are examiner guidance to reveal
after the learner attempts a question, not a script to read first.

The supplied sheet accompanies the pack so a remote agent can read the same
requirements. The ignored subject PDF remains a local reference. Repository
navigation now explains that distinction. No production logic changed.

## Evidence

All 67 tests, flake8, strict mypy, and bundled-map benchmarks pass. Documentation
checks confirm local links and 144 unique cards with balanced difficulty tiers.
Six worked scenarios were checked against actual code, including cancellation
propagation and capacity-dependent swaps. Earlier audit probes and the exact
reproduction blocks are described in the audit; hypothetical mutation examples
are not presented as twelve executed mutant tests.

## Next

Use the published pack for an adaptive practice session, then the exact timed
usage-display drill with real learner implementation and execution. Confirm
official submission scope and revision separately from the GitHub practice
repository. Optimize the remaining performance checkboxes only if desired.
