# VIS Terminal replay colors and cleanup

Read: [terminal_renderer.py](../../../terminal_renderer.py),
[renderer tests](../../../tests/test_terminal_renderer.py), [learning 14](../../learning/14-rendering.md).
Evaluation links: Visualization features, Code quality, Live coding. Require
accurate separation between replaying events and making scheduling decisions.

### VIS-E01 — Easy · responsibility
**Ask:** What does TerminalRenderer receive, and what decisions does it never make?
**Listen for:** Parsed map and completed movement lines; display/replay positions,
not route choice or capacity arbitration. It trusts generated schedules rather
than replacing the independent validator.
**Probe:** Why doesn't sleeping between frames increase the schedule's turn count?

### VIS-E02 — Easy · waiting
**Ask:** How can the renderer show a drone that has no token in the current line?
**Listen for:** Retains positions across turns; tokens update only moved drones;
moved set distinguishes waiting except delivered drones. Initializes all at
start and displays turn zero.
**Probe:** Why not rebuild positions solely from each line's tokens?

### VIS-E03 — Easy · terminal modes
**Ask:** Explain TTY detection, TERM=dumb, and NO_COLOR.
**Listen for:** Interactive terminal enables redraw/delay unless dumb; redirection
gets plain no-delay frames; NO_COLOR disables color but may preserve redraw.
Escape sequences instruct the terminal; they are not ordinary text labels.
**Probe:** Why might a piped run be a poor demonstration of colored visualization?

### VIS-M01 — Medium · reverse-link trace
**Ask:** A link is stored as restricted-start and D1 travels from start to restricted.
How does the renderer find the intended destination?
**Listen for:** Uses previous location and other endpoint, not blindly the stored
second label. Target becomes a Connection label in positions and pending records
its destination; arrival clears pending.
**Probe:** Which existing test exercises reverse stored orientation?

### VIS-M02 — Medium · mutation
**Ask:** Remove the finally block restoring terminal state. What is the failure
and how would you test it without watching the terminal?
**Listen for:** Cursor may remain hidden/attributes altered on interruption or
errors. Fake TTY stream plus mocked sleep raising KeyboardInterrupt; inspect
cleanup sequences. Successful animation alone does not cover interruption.
**Probe:** Why is cleanup outside only the successful-loop path important?

### VIS-M03 — Medium · color policy
**Ask:** What happens when input specifies a custom color name absent from COLORS?
**Listen for:** Stable ANSI approximation based on byte sum; legal arbitrary
name not rejected. Known names use mapped approximation. Color disabled uses
plain name. Discuss contrast/readability limitations, not exact RGB promises.
**Probe:** Why sanitize control characters in displayed labels?

### VIS-A01 — Advanced · live task
**Ask:** Can we compute connection capacity usage by counting drones whose final
positions are Connection objects? Give a counterexample.
**Listen for:** No: normal one-turn traversals end at a Hub, and restricted arrivals
also finish at a Hub while using a link. Need move events/previous positions or
accepted proposals for every token; count both directions with canonical identity.
**Probe:** Separate “currently in transit” from “used this link during this turn.”

### VIS-A02 — Advanced · change design
**Ask:** Replace the hub list with a coordinate-based network view. What problems
must be solved beyond printing x and y?
**Listen for:** Scaling/negative bounds, overlapping hubs, edge crossings, labels,
terminal resize/height, route/transit placement, colors and fallback. Keep replay
semantics separate; propose a testable layout layer rather than rewriting planner.
**Probe:** Do geometric edge lengths change travel cost?

### VIS-A03 — Advanced · state contract
**Ask:** The renderer accepts generated schedules rather than validating all rules.
What should change if users can load arbitrary external schedule files?
**Listen for:** Add validation boundary before playback or clearly defined streaming
validation; invalid targets/IDs/transit/timing must not silently render as valid.
Reuse protocol parser and validator, avoid duplicating subtly different rules,
consider partial-output policy.
**Probe:** Would catching unknown target names alone be sufficient?
