# Replay a schedule in the terminal

Prerequisite: [the CLI](13-cli.md).

Rendering transforms already-decided events into a display. The renderer has
its own replay state, but it does not decide which drone may move. Keeping
those responsibilities separate lets us improve presentation without changing
the schedule's meaning.

## Inputs and local replay state

`TerminalRenderer(map_data).play(turn_lines, delay=0.3)` receives map labels and
rules for display plus the chosen movement lines. It creates a positions
dictionary mapping each drone ID to the start hub name. A second dictionary
tracks pending transit destinations.

It first draws turn zero. For each subsequent line, it parses tokens with the
same `parse_movement` function used by the validator. Mentioned drones change
position; omitted drones remain in place. An ID's membership in the current
`moved` set distinguishes movement from waiting. A drone at the end is labeled
delivered even when it has no token on later turns.

This is replay state, not a second route planner. The renderer trusts generated
schedules; it does not reimplement capacity validation.

## A frame's contents

The header shows turn number, total turns, and delivered count. Hubs appear in
map order, with text zone labels and their occupants. A final row lists drones
on connections and their pending destinations.

Colors apply to hub labels. Common names map to ANSI colors; custom names
receive a stable approximation computed from their UTF-8 bytes. This provides
visual feedback without rejecting legal arbitrary color names. It does not
claim exact color reproduction for every possible word or terminal theme.

Coordinates are available in map data, but this renderer does not use them
to lay out a network. A hub list keeps the first implementation small and
readable. Large maps may exceed the visible terminal height.

## What ANSI and TTY mean

ANSI escape sequences tell a compatible terminal to change presentation.
For example, `\033[32m` selects green text and `\033[0m` resets attributes.
Cursor controls clear the display and position the next frame at the top.
These are instructions embedded in the output stream, not characters intended
to be read as ordinary text.

`stream.isatty()` checks whether output is attached to a terminal. Redirected
output should remain readable in a file, so it gets plain frames without
cursor controls or sleeping. `TERM=dumb` disables animation even for a terminal.
The presence of `NO_COLOR` disables color but does not disable interactive
frame replacement.

`time.sleep(delay)` separates visual frames; it does not affect simulated turn
counts. A three-turn schedule stays three turns whether playback uses zero or
one second per frame.

## Cleanup is part of correct display behavior

Playback hides the cursor to reduce flicker. A `finally` block restores the
cursor and resets attributes when the method exits, including when Ctrl-C
raises KeyboardInterrupt during a delay. Without cleanup, the user's shell
could be left with a hidden cursor after the program stops.

The output stream is injectable. Tests can use a StringIO-like object that
pretends to be a terminal, inspect escape sequences, and simulate interruption
without requiring a human to watch a real terminal.

## Say it aloud

- “Animation replays the chosen schedule; it does not slow down or reschedule
  simulated movement.”
- “Omitted tokens preserve positions, which is how waiting becomes visible.”
- “Terminal detection prevents escape codes and delays from polluting files.”
- “Cleanup must run on interruption as well as successful completion.”

## Try it

Run the restricted example visually and redirect the same command to a file.
What should differ? What should remain the same?

**Check your answer:** interactive output redraws and may sleep; redirected
output retains plain frames with no delays. The positions, transit turn,
arrival turn, and number of simulated turns remain the same.

Read [terminal_renderer.py](../../terminal_renderer.py) and
[its tests](../../tests/test_terminal_renderer.py).
Next: [complexity](15-complexity.md).
