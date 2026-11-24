# Command line interfaces and movement output

Prerequisite: [testing](12-testing.md).

The command-line entry point connects the components to the outside world.
It should understand arguments, report failures, and select output behavior.
It does not need to contain the pathfinding or capacity-selection algorithm.

## Follow a real command

```sh
python3 main.py maps/easy/02_simple_fork.txt
```

Python executes `main.py`. Argparse reads one positional map path and optional
flags. The path is converted into a `Path` object. The parser reads the map,
Graph indexes it, RouteFinder produces candidates, and FleetPlanner selects a
schedule. Finally, the CLI prints one line per turn.

`--visualize` changes how that completed schedule is presented. `--delay 0.5`
sets the visual frame delay. A negative, infinite, or NaN delay is rejected.
A value being a Python `float` does not by itself make it a meaningful duration.

## stdout stderr and exit status

stdout carries the requested output. stderr carries diagnostics. A shell or
another program can capture these separately. Mixing a debug message into
stdout would break a consumer expecting only movement tokens.

| Status | Meaning |
| --- | --- |
| 0 | Successful run or help |
| 1 | Input or scheduling failure |
| 2 | Invalid command-line usage |
| 130 | Visual playback interrupted with Ctrl-C |

The main function returns an integer. At the file's bottom,
`raise SystemExit(main())` passes that result to the process. The surrounding
`if __name__ == "__main__"` prevents automatic execution when tests import
`main` as a function.

Argparse normally exits by raising SystemExit for help or usage failures. This
implementation catches that inside `main()` and returns the code, making the
function straightforward to call in tests.

## The movement format is a contract

A normal movement token is `D<ID>-<hub>`. Transit is
`D<ID>-<connection-label>`. Spaces separate movements; newlines separate turns.
There is no token for a drone that waits. Drone IDs are sorted for reproducible
output, but that order does not turn simultaneous moves into sequential ones.

The shared parser uses:

```python
r"D(\d+)-(.+)"
```

`D` is literal. `\d+` captures one or more decimal digits. The dash separates
the ID from the target. `.+` captures a nonempty target, including dashes inside
a connection label. `fullmatch` requires the entire token to match. The parser
then verifies that the numeric ID belongs to the fleet.

This only validates token syntax and ID range. Whether a target is adjacent,
blocked, or a legal transit destination is a separate replay rule.

## Why output is collected before printing

Fleet planning compares two complete simulation results. Returning lists makes
completion time easy to compare and allows either plain printing or visual
replay afterward. It also means scheduling errors are detected before any
partial schedule is printed by the normal CLI.

The tradeoff is memory: the program retains all movement lines. A streaming
architecture would need a different way to compare plans or would regenerate
only the chosen schedule for output.

## Read the code and say it aloud

Read [main.py](../../main.py) and `parse_movement` in
[formatting.py](../../formatting.py).

- “The CLI orchestrates components and translates errors into user-visible
  messages and process statuses.”
- “Plain stdout remains a stable movement format.”
- “Syntax parsing does not establish movement legality.”

## Try it

Would `D2-start-restricted` be correctly interpreted by splitting on every dash
and expecting exactly two pieces? Where should a missing-map-file error go?

**Check your answer:** no; the connection label contains its own dash. Split
or capture the ID separately from the entire target. The error goes to stderr,
with a failing exit status and no movement lines on stdout.

Next: [terminal rendering](14-rendering.md).
