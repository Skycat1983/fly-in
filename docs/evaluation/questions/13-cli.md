# CLI Arguments output protocol and failures

Read: [main.py](../../../main.py), movement helpers in [formatting.py](../../../formatting.py),
[learning 13](../../learning/13-cli.md). Evaluation links: Basic functionality,
Error handling, Simulation ends correctly, Makefile, Live coding.

### CLI-E01 — Easy · interface
**Ask:** What does the positional argument mean, and which flags change presentation?
**Listen for:** Path to map; --visualize selects replay; --delay sets frame delay
but not simulated movement cost. --help describes usage. A finite nonnegative
float is required for delay.
**Probe:** Would --delay 0 make restricted travel instantaneous in simulation?

### CLI-E02 — Easy · streams
**Ask:** Why separate stdout from stderr?
**Listen for:** Default stdout is machine-readable movement lines; errors go to
stderr without masquerading as turns. Shells/tests can capture them separately.
Visual mode explicitly uses an alternate presentation.
**Probe:** Where should trial-planning debug information go?

### CLI-E03 — Easy · exit status
**Ask:** Explain statuses 0, 1, 2 and 130 in this CLI.
**Listen for:** Success/help; map/file/scheduling error; usage error; interrupted
visual playback. main returns code; __main__ guard raises SystemExit with it.
Argparse SystemExit is caught to make direct function tests convenient.
**Probe:** Why doesn't importing main automatically run a simulation?

### CLI-M01 — Medium · token parsing
**Ask:** Explain why parse_movement uses fullmatch and captures the whole target
after the drone ID, including possible dashes.
**Listen for:** Require complete syntax Ddigits-nonemptytarget; connection labels
contain a dash, so unrestricted splitting expecting two fields fails. Range-check
ID separately; target syntax does not prove adjacency or transit legality.
**Probe:** Does D999-start become valid merely because the regex matches?

### CLI-M02 — Medium · mutation
**Ask:** Move the print loop inside the trial simulation before the planner chooses
a schedule. What user-visible problem might result?
**Listen for:** Both trial outputs or a discarded/partial plan could escape;
line count no longer describes one chosen schedule. Current design collects
results and prints only the winner, preserving error behavior and replay.
**Probe:** How would streaming require a different planning/output contract?

### CLI-M03 — Medium · error path
**Ask:** Trace a missing file, invalid UTF-8, and a disconnected valid map through
exception handling. Which layer differs?
**Listen for:** File/Unicode failures caught around parsing; disconnected graph
returns no candidates, planner raises ValueError, second catch reports it.
All return1 with Error on stderr and no movement lines for these tested cases.
**Probe:** Which mistakes would a blanket except Exception with silent success hide?

### CLI-A01 — Advanced · mutation
**Ask:** Remove the finite-delay check while retaining float conversion. Why might
NaN or infinity create a delayed failure?
**Listen for:** Both can be parsed as floats but are invalid meaningful sleep
intervals; interactive sleep may raise or behave unexpectedly. Renderer also
validates delay, so current redundant boundary validation may still catch them.
Trace both layers before claiming an uncontrolled crash.
**Probe:** Which behavior would differ for nonvisual runs with an invalid delay flag?

### CLI-A02 — Advanced · live-task design
**Ask:** Add per-turn capacity usage without breaking the plain movement protocol.
What interface and stream would you choose?
**Listen for:** Opt-in flag/view, visual frame annotation or stderr diagnostics;
normal output unchanged. Define selected zone/link, error for unknown selection,
occupancy timing and actual link-use count. Any justified architecture-fitting
entry point satisfies the live task; GUI not mandatory.
**Probe:** Where would you compute link usage so normal moves are counted too?

### CLI-A03 — Advanced · resilience beyond the sheet
**Ask:** What other output failures should a robust CLI consider beyond tested bad
input paths? How would you test one without destabilizing the project?
**Listen for:** Broken pipe, encoding limitations, output device errors, interruption
outside playback. Current tests do not prove all are handled. Use captured
subprocesses or injected streams; choose explicit exit semantics. Do not claim
universal graceful handling from the existing exception list.
**Probe:** Should an unavailable output device produce a fabricated valid schedule?
