# Session formats for voice practice

Use [EXAMINER.md](EXAMINER.md) for interaction and scoring rules. Times are
practice budgets, not official evaluation durations except the sheet's
10-minute live-coding task. Stable card IDs are in [the question index](README.md).
Never read an answer key before the learner has attempted its question.

## 1 Strict mock defense in sheet order

Suggested 45–60 minutes plus a separate ten-minute coding attempt. Defer
teaching feedback until the end. Ask follow-ups to clarify, not to supply answers.

| Stage | What to inspect or ask | Suggested cards |
| --- | --- | --- |
| Preliminaries | Presence, intended repository, allowed files, tool stop conditions | REQ-E03, REQ-A03, DEV-E03, DEV-A03 |
| README | Purpose, instructions, resources/AI scope, algorithms, visualization/example | REQ-M01, DEV-A02 |
| Structure | Class responsibilities, type safety, custom graph, Makefile | OOP-E01, OOP-A01, GR-E02, DEV-E01, DEV-M01 |
| Parser | Real input defaults and rejection of every error category | SYN-E01, SYN-M01, SYN-M03, PAR-E01, PAR-M02 |
| Mechanics | Hub/link capacity, zone cost, restricted timing | DRN-E03, DRN-M01, SCH-E02, SCH-M01 |
| Visualization | Demonstrate actual terminal behavior | VIS-E01, VIS-E03, VIS-M02 |
| Basic behavior | Linear/fork, output format, waiting omission, termination | REQ-M03, CLI-E02, CLI-M01, VAL-A02 |
| Pathfinding/conflicts | Weighted routes, bottlenecks, spread fallback | DIJ-E01, DIJ-M01, FLT-M02, SCH-M02 |
| Explanation | Complexity, choices, limitations | PRI-A01, PERF-M01, PERF-M02, SCH-A02 |
| Performance | Validity first, then sheet-specific margin/exact checks | VAL-E01, PERF-E03, PERF-A02 |
| Edge cases | Disconnected graph and very high capacity | CLI-M03, GR-M02, VAL-A01 |
| Code quality | Read a selected method and explain tradeoffs | PY-M02, DEV-M03, OOP-A01 |
| Live coding | Exact usage-display task, actual execution | See live-coding.md |
| Bonus | Challenger criterion, no invented bonus success | PERF-E03 |

The agent should record Verified/Not met/Not observed rather than claiming a
real grade. If a stop condition is demonstrated, explain it accurately; ask
whether to continue educational discussion, as the sheet permits. Do not
turn an optimization miss into a failing functional criterion.

## 2 Teach then quiz

Suggested 20 minutes on one topic. Ask an easy card first to locate the
prerequisite gap. Teach with a tiny concrete example, then ask a different
example without hints. Advance to medium only when the learner can explain
cause and effect. End with one mutation or design question and two review cards.

Example route: DRN-E01 → teach source index versus elapsed time → DRN-M01 →
DRN-M02 → DRN-A01. Do not simply repeat the same question until its answer is memorized.

## 3 Adaptive mixed retrieval

Suggested 15–25 minutes. Start with REQ-M01 and choose the next question based
on weak transitions. Mix at least three areas and vary formats. After two
strong answers raise difficulty; after two weak ones simplify. Revisit a
previously missed concept later using a new fixture. Save only observed results.

A balanced session might use PY-E03, PAR-M02, DIJ-M01, SCH-M01, VIS-A01,
PERF-E03, and DEV-M03. Avoid spending the whole session on the learner's strongest topic.

## 4 Predict the next turn

Use the linear, restricted, fork, wide-route, merge, or opposing-swap fixture.
State exact positions, route indices, pending destinations, hub capacities,
and link capacities. Ask for proposals first, accepted moves second, final
positions third, output fourth. Reveal one stage at a time.

Then vary one parameter: increase hub capacity only; increase link capacity
only; reverse stored connection orientation; make a destination restricted.
Ask which predictions change and which do not. Use DRN-M01, SCH-M01,
SCH-M03, GR-M03, and VIS-M01 as entry cards.

## 5 Comment out one line

Read the current symbol and show a small code excerpt. Quote the precise line
or branch to be removed, not a stale line number. Request the four-part
prediction from EXAMINER.md: invariant, witness, observed effect, regression.

Suggested safe conceptual mutations: remove route.reverse; remove reverse
adjacency assignment; remove duplicate metadata or drone-ID check; increment
route index early; double-count mandatory arrival; skip reprojecting after
removal; remove terminal cleanup. For visited/score changes, reward nuanced
“not necessarily observable on this model” answers supported by reasoning.

Do not execute edits without a separate hands-on request. After prediction,
compare against the actual guard/caller chain; an error may be caught by a
later layer rather than becoming an uncontrolled crash.

## 6 Diagnose an unknown fault

Give only a symptom and minimal input, not the faulty line. Examples:

- Four apparently valid lines but one drone never arrives: VAL-A02.
- A backward-defined link makes the destination unreachable: GR-M01.
- Restricted arrival reports capacity overflow for one drone: SCH-A01.
- CLI chooses six turns instead of four on the fork: FLT-M03.
- Cursor remains hidden after Ctrl-C: VIS-M02.
- Default output contains a non-movement line: REQ-M03.

Ask for hypotheses, discriminating observations, smallest regression, and fix
scope. Do not reward immediately naming a familiar method without explaining
how the evidence distinguishes alternatives.

## 7 Design review beyond the assignment

Suggested 30 minutes. Pick one extension: three-turn transit, dynamic zone
capacity, parallel links, weighted fleet allocation, coordinate rendering,
streaming output, or time-expanded planning. Label it as an extension.

Ask for requirements, data model, affected modules, invariants, migration,
tests, complexity, and alternatives. Challenge one assumption at a time.
Accept several defensible solutions; “use a library” is insufficient where
the subject forbids graph-logic libraries. Do not demand production implementation
in the time available for a discussion.

## 8 Live coding or voice-only design rehearsal

Use [live-coding.md](live-coding.md). In an actual coding rehearsal the learner
edits an isolated copy, runs it, and demonstrates the change. In a voice-only
session, ask them to narrate edits and tests; label implementation and timing
as unverified. The AI must not implement the answer and then score the learner
as if they wrote it.

## Debrief and spaced review

Give three kinds of feedback: a concept understood, a specific misconception,
and a concrete next action. Refer to card IDs and learning lessons. Ask a
transfer question on the weakest area before ending if time permits.

For future sessions, revisit weak cards soon with new examples, then mix them
with other topics after a longer gap. Use learner-requested saved records or
a portable summary; do not assume persistent memory across voice sessions.
