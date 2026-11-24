# Parsing validation and useful errors

Prerequisite: [objects and types](03-objects-and-types.md).

A parser turns text into structured values. Validation asks whether those
values obey the domain rules. Separating these jobs makes failures easier to
explain: malformed syntax and an unknown connection endpoint are different
problems, even though both reject a map.

## Follow one record through the layers

Take this input line:

```text
hub: middle 1 -2 [color=blue zone=priority max_drones=3]
```

1. `InputParser._read_lines` removes comments and whitespace, skips empty
   lines, and retains the original line number.
2. `RecordParser.parse` partitions at `:`. The prefix `hub` selects the hub
   parser from a dispatch dictionary.
3. `split_metadata` separates `middle 1 -2` from the bracketed assignments.
   It returns a body string and a dictionary of string values.
4. The record parser checks the name and number of fields, converts coordinates
   with `int`, converts the zone with `ZoneKind`, and converts the capacity.
5. The resulting Hub contains typed values, not fragments of input syntax.
6. Whole-map validation checks relationships such as duplicate hub names and
   links referring to hubs that were defined too late.

This progression is text → tokens → typed records → validated map.

## The Python operations involved

`text.partition(":")` returns three pieces: before, separator, after. If the
separator is absent, the middle piece is empty. It splits only once.
`split()` separates whitespace-delimited fields. `strip()` removes surrounding
whitespace. None of these operations validates a complete map by itself.

The metadata parser checks opening/closing brackets, nested brackets, extra
text after metadata, duplicate keys, and missing key/value parts. Accepting
`color=red` does not imply accepting `[color=red] extra`.

`values = dict(raw_metadata)` makes a shallow copy. Helpers use `pop` to consume
known keys from that copy. Remaining keys become extension metadata. This
preserves the original dictionary passed by the caller.

## Local and whole-map validation

A non-integer coordinate can be rejected as soon as its record is read.
A duplicate name needs knowledge of another record. A connection to a later
hub needs both endpoint identities and their source line numbers.

That is why the parser retains pairs such as `(line_number, hub)` temporarily.
Source locations are useful while validating, but are not part of simulation
state. The final MapDefinition contains the domain values.

Start/end `max_drones` metadata is ignored, even if non-numeric, as the subject
specifies. Regular-hub and link capacities must be positive. Unknown metadata
is preserved, whereas an unknown zone type is an error. Different fields have
different contracts; “validate everything the same way” would be incorrect.

## Resource and exception handling

`with path.open(...) as file` closes the file even if parsing fails. `_read_lines`
uses `yield`, so it produces one cleaned record at a time instead of first
building a list of every raw line.

An invalid integer raises `ValueError`. The parser wraps it in
`InputFormatError` with the field and line number. `raise ... from error`
retains the original cause for debugging. The CLI catches the domain error,
prints a clear message to stderr, and exits unsuccessfully.

Do not catch an error and silently substitute zero: that hides invalid input
and moves the failure into unrelated scheduling code.

## Read the code and say it aloud

Read [syntax.py](../../parse/syntax.py), [records.py](../../parse/records.py),
[parser.py](../../parse/parser.py), then [validation.py](../../parse/validation.py).

- “Parsing knows the file syntax; simulation receives already typed data.”
- “A dispatch dictionary chooses the record parser from the prefix.”
- “I retain line numbers until validation finishes so errors identify causes.”

## Try it

Classify these as record-level or whole-map errors: `x=hello` as a coordinate;
two hubs named `a`; a connection before its destination is defined;
`[color=red color=blue]`.

**Check your answer:** record-level, whole-map, whole-map, record-level.

Build checkpoint: parse a small valid map and predict the error for one invalid
variant before running it. Next: [graphs](05-graphs.md).
