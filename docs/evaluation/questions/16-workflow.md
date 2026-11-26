# DEV Development tools debugging documentation and review

Read: [Makefile](../../../Makefile), [requirements](../../../requirements.txt),
[README](../../../README.md), [learning 16](../../learning/16-python-and-tools.md).
Evaluation links: Makefile, Type safety/style stop conditions, README, Code quality,
Work submission, Live coding. These are engineering questions, not just algorithm trivia.

### DEV-E01 — Easy · tools
**Ask:** What distinct questions do unittest, flake8, and mypy answer?
**Listen for:** Executed behavior, style/static issues, annotation consistency.
None alone proves correctness or optimal scheduling. Sheet directly requires
flake8 and mypy success; mandatory flags are in Makefile.
**Probe:** Can a type-correct implementation violate capacity rules?

### DEV-E02 — Easy · environment
**Ask:** Does running Fly-in require the packages in requirements.txt? What is a venv for?
**Listen for:** Runtime uses standard library; listed flake8/mypy support development.
Venv isolates installed packages/interpreter resolution; not a different source
checkout. .venv is ignored. Python version requirement still matters.
**Probe:** Why use python -m pip instead of assuming a bare pip belongs to that interpreter?

### DEV-E03 — Easy · Git
**Ask:** Distinguish saving a file, staging, committing, and pushing.
**Listen for:** Working tree, selected index snapshot, local history, remote transfer.
A push to origin GitHub does not update a different Vogsphere repository unless
explicitly configured/performed. Read status/remotes before assuming submission.
**Probe:** Can an untracked evaluation file appear in a fresh clone?

### DEV-M01 — Medium · Make
**Ask:** Explain PYTHON ?= python3, MAP overrides, and .PHONY.
**Listen for:** Default variable assignment unless set; command-line overrides
choose interpreter/map; phony targets run recipes despite matching filenames.
Review recipes rather than assuming the target name guarantees behavior.
**Probe:** What should clean remove, and what must it preserve?

### DEV-M02 — Medium · debugging
**Ask:** Pause before a restricted proposal is applied and inspect old/new state.
How would you do that with pdb?
**Listen for:** make debug restricted map; import simulator in debugger if needed;
break simulator.Drone.apply_move, continue, print self.location/index and move
pending/destination. Distinguish n/s/c/p/q; predict before stepping.
**Probe:** Why might a dotted function breakpoint fail before the module is imported?

### DEV-M03 — Medium · regression workflow
**Ask:** You find a valid capacity-two swap is rejected. What is a disciplined
sequence from reproduction to review?
**Listen for:** Minimal map/state, failing regression, identify sequential snapshot
assumption, fix simultaneous selection, replay output, run focused then relevant
broader checks, inspect diff, document behavior and limits. Preserve user changes.
**Probe:** What would a test asserting only “no exception” fail to establish?

### DEV-A01 — Advanced · mutation
**Ask:** Replace the strict imports of MapDefinition from parse with an implicit
re-export from graph. Why might ordinary runs work but strict mypy complain?
**Listen for:** Runtime imported name exists, while strict no-implicit-reexport
rules require explicit exported API or direct source import. Type checker configuration
and runtime name binding are related but distinct. Use observed diagnostics,
not a guess that Python import itself must fail.
**Probe:** Why is a direct domain-model import clearer here?

### DEV-A02 — Advanced · responsible disclosure
**Ask:** What should the README say about AI use, and what cannot documentation
substitute for during evaluation?
**Listen for:** Accurate scope including generated implementation/tests/docs and
review; no false authorship/unaided claims. Learner must explain and modify code;
passing checks and rehearsed text don't establish understanding. Peer review
is valuable independent feedback.
**Probe:** How would you admit an unfamiliar line while still reasoning constructively?

### DEV-A03 — Advanced · review and deployment scope
**Ask:** The sheet says only requested files belong in submission, but we keep a
large training directory. Propose a safe preparation workflow.
**Listen for:** Confirm evaluator scope, retain learning material in accessible
practice location/branch if required, inspect intended submission tree and
actual official remote revision. No automatic deletion/force push; separate
study artifacts from evidence about submitted code. Track reproducible checks
against the selected revision.
**Probe:** Why is a clean GitHub working tree insufficient evidence for the official repository?
