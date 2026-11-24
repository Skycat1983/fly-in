# Terminal visualization — 2026-11-16

## Goal and obstacle

Add colored visual feedback while keeping scheduling and display independent.
Movement lines omit waiting drones and represent restricted transit with a
connection label, so playback must retain positions between turns and determine
the destination from the drone's previous hub, not the link's stored direction.

## Decision and reason

`TerminalRenderer` receives the parsed map and completed schedule. It displays
turn zero and then applies each line to its own position dictionary. Unmentioned
drones remain in place. Hub rows show zone types and waiting/delivered labels;
a transit row names each in-flight drone's connection and destination.

The renderer and validator share `formatting.parse_movement`, extracted from
the validator's token parser. Validation still independently checks scheduling
rules; the renderer only displays generated schedules. The simulator and fleet
planner are unchanged.

The CLI uses argparse for `--visualize`, `--delay`, and help. Default output
remains movement lines. `make visualize` provides a shortcut. Interactive
terminals redraw using ANSI controls; a finally block restores the cursor,
including on Ctrl-C. Redirected output and dumb terminals receive plain frames
without sleeps. NO_COLOR disables colors. Named colors use ANSI approximations;
unknown names fall back to plain labels.

## Evidence

All 53 tests and `make lint` pass. Tests cover default movement output,
redirected visual frames, waiting and delivery, restricted transit in both
stored link orientations, color output, NO_COLOR, dumb terminals, playback
interruption, invalid delays, and shared token parsing. A PTY smoke run checked
the four-turn fork playback. `make benchmark` retains all previous turn counts
and valid schedules; all nine required targets pass.

## Next

Expand malformed-input and scheduling edge-case coverage, then complete the
root submission README. This renderer lists hubs in input order; coordinate
layout and fitting large maps into small terminals remain possible improvements.
