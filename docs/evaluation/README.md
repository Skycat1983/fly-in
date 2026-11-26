# Evaluation audit and voice practice

This directory serves two different purposes: an evidence-based review of the
supplied evaluation sheet, and an examiner pack for interactive practice with
an AI that can read this repository. Use the existing [learning course](../learning/README.md)
for explanations; use this pack to test whether you can produce them yourself.

## Start a voice session

Give the agent this instruction, by voice or text:

> Read docs/evaluation/EXAMINER.md, then run a 20-minute adaptive practice
> session. Start at medium difficulty, ask one question at a time, wait for my
> answer, and do not reveal the answer guide first. Verify code-specific
> questions against the repository. End with my weak areas and a next-session
> plan. Do not edit files unless I explicitly ask.

For a remote agent, use the `main` branch of
[Skycat1983/fly-in](https://github.com/Skycat1983/fly-in). Ask it to identify the
revision it can read and confirm that this directory and the checked-in
[evaluation sheet](../../fly-in-evaluation.md) exist. A stale checkout or a
cached summary may predate this pack. It should report that limitation rather
than pretend it has read the new files. Reading practice materials does not
require changing the checkout or fetching over local modifications.

If starting from scratch, say: “Use build-rehearsal.md. Teach one prerequisite,
ask its first question, wait for my answer, and use the exit exercise to decide
when to move on.” If preparing immediately for evaluation, start with the
audit and ordered mock session instead.

Other requests you can make:

- “Run the evaluation sheet in order. Distinguish code evidence from what I
  personally demonstrate.”
- “Teach then quiz me on restricted movement, starting easy.”
- “Show a small code excerpt and ask what happens if a line is removed.”
- “Give me a debugging case without telling me which component is wrong.”
- “Challenge my algorithm choices and ask for counterexamples.”
- “Run the exact ten-minute capacity-display live-coding task.”
- “Quiz me only on parsing, including malformed input and Python syntax.”
- “Use advanced questions beyond the assignment; label them as extensions.”

These instructions do not assume any particular voice product or automatic
repository connection. The agent must actually have file-reading access. If
it cannot inspect files or run tools, it should say so and conduct conceptual
practice without claiming to have verified current code.

## Documents

| Document | Purpose |
| --- | --- |
| [Audit](audit.md) | Requirement-by-requirement result and remaining risks |
| [Examiner instructions](EXAMINER.md) | How to conduct, adapt, and assess a session |
| [Session plans](sessions.md) | Evaluation, teaching, trace, mutation, debugging, and design modes |
| [Build rehearsal](build-rehearsal.md) | Eleven stages from requirements to submission, with deliverables and exit exercises |
| [Worked traces](worked-traces.md) | Six detailed state/count/heap exercises, with tiered follow-ups |
| [Mutation laboratory](mutation-lab.md) | Twelve precise change predictions, minimal witnesses, and testing discussions |
| [Answer rubric](answer-rubric.md) | Calibrated example answers, misconceptions, and targeted remediation |
| [Live-coding drills](live-coding.md) | Exact assessment task plus broader modification exercises |
| [Source coverage](coverage.md) | Map every production module and development area to practice |
| [Reproduction](reproduce.md) | Rerun evidence checks and sheet-specific thresholds |
| [Session record template](session-template.md) | Optional progress record; never fabricate learner results |

## Question bank

Each topic contains three easy, three medium, and three advanced cards: **144
cards across 16 topics**. Stable IDs such as `SCH-M02` make follow-up and spaced
review possible. Each card has a prompt, answer criteria, and a follow-up.
The answer criteria are for the examiner to read silently, not a script to
read before the learner attempts the question.

The six `WT` traces, twelve `MUT` cases, build-stage exercises, and `LC` live
drills supplement those 144 cards. Choose a few per session; this is a reusable
curriculum, not a checklist to rush through in one sitting. Follow-ups in each
format can be made easier or more advanced without inventing new requirements.

| Prefix | Topic | Code or process |
| --- | --- | --- |
| [REQ](questions/01-requirements.md) | Requirements and architecture | Rules, evaluation, component boundaries |
| [PY](questions/02-python.md) | Python language and containers | References, typing syntax, iteration, formatting dispatch |
| [OOP](questions/03-models.md) | Objects and domain models | Dataclasses, enums, state ownership |
| [SYN](questions/04-syntax.md) | Text parsing | Metadata, integers, mutation, errors |
| [PAR](questions/05-parser.md) | Whole-map validation | Record dispatch, identities, package interfaces |
| [GR](questions/06-graph.md) | Graph representation | Adjacency, direction, weights |
| [DIJ](questions/07-routing.md) | Route search | Heap, relaxation, reconstruction |
| [PRI](questions/08-priority.md) | Priority preference | Lexicographic scores and correctness |
| [DRN](questions/09-drone.md) | Drone state and restricted transit | Proposals, transitions, reservations |
| [SCH](questions/10-scheduling.md) | Simultaneous scheduling | Projected counts, pruning, conflicts |
| [FLT](questions/11-fleet.md) | Candidate routes and fleet plans | Exclusions, assignment, fallback |
| [VAL](questions/12-validation.md) | Independent validation and testing | Replay, negative tests, mocks |
| [CLI](questions/13-cli.md) | CLI and protocol | Arguments, output, statuses, resource errors |
| [VIS](questions/14-rendering.md) | Visualization | Replay state, TTY, colors, cleanup |
| [PERF](questions/15-performance.md) | Complexity and optimization | Time, memory, thresholds, experimental design |
| [DEV](questions/16-workflow.md) | Engineering workflow | Make, tools, Git, disclosure, debugging |

Start with REQ/PY/OOP/SYN/PAR/GR if learning from scratch. Continue with
DIJ/DRN/SCH/FLT/PRI, then VAL/CLI/VIS/PERF/DEV. For a mock defense use
[sessions.md](sessions.md), which follows the evaluation order instead.

## Important findings before practicing

The supplied sheet differs from the earlier subject targets stored in
`benchmark.py`. All nine required maps replay validly, but circular loop misses
the sheet's +25% margin; circular loop and priority puzzle miss exact optimum.
The challenger misses the sheet's 43-turn bonus. The sheet says speed does not
cause failure or affect the grade. Never convert these findings into an
invented numeric evaluation score.

Submission repository/file scope, interpretation of “completely OOP,” your
spoken explanation, and the live-coding demonstration still require human
review. Read the audit before saying that the assignment “passes everything.”
