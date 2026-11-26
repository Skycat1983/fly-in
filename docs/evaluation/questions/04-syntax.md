# SYN Text syntax conversion and metadata

Read: [syntax.py](../../../parse/syntax.py), [errors.py](../../../parse/errors.py),
[records.py](../../../parse/records.py), [learning 04](../../learning/04-parsing.md).
Evaluation links: Input files, Error handling, Type safety. Ask for concrete
strings, return values, and error locations.

### SYN-E01 — Easy · trace
**Ask:** What does split_metadata return for 'middle 1 0 [color=blue max_drones=2]'?
**Listen for:** Body 'middle 1 0' and a dict with string values 'blue' and '2'.
It separates syntax; numeric conversion happens afterward. No metadata produces
an empty dictionary rather than invented default strings.
**Probe:** Which layer supplies the default capacity one?

### SYN-E02 — Easy · exceptions
**Ask:** Why turn int conversion's ValueError into InputFormatError?
**Listen for:** Add source line and field meaning, give callers a domain-specific
failure to catch, preserve original cause via raise ... from. Do not silently
replace malformed input with zero.
**Probe:** What should the CLI print, and on which stream?

### SYN-E03 — Easy · token operations
**Ask:** Contrast partition(':') with split(), using a hub record.
**Listen for:** Partition gives before/separator/after at first occurrence and
signals a missing delimiter. Split on whitespace separates body fields. Neither
operation by itself verifies field count, valid metadata, or graph relationships.
**Probe:** Why is the separator value worth checking?

### SYN-M01 — Medium · malformed cases
**Ask:** Give three distinct bracket/metadata mistakes and predict their rejection.
**Listen for:** Missing bracket, nested brackets, duplicate keys, text after
closing bracket, empty key/value or stray closing bracket before metadata.
Use actual source branches; malformed syntax should not become a hub name or
quietly overwrite an earlier key.
**Probe:** Which check catches 'middle] 1 0 [color=red]'?

### SYN-M02 — Medium · mutation
**Ask:** If values = dict(raw_metadata) becomes values = raw_metadata in
_parse_hub_metadata, what changes?
**Listen for:** pop operations now consume the caller's dictionary. The current
one-pass parser might still work, but the documented no-mutation contract and
reuse/debugging behavior change. A direct helper test should compare the input
before and after, not just the returned Hub.
**Probe:** Is a shallow copy sufficient when the dictionary values are strings?

### SYN-M03 — Medium · defaults and exceptions
**Ask:** How should [max_drones=bad] behave on start versus an ordinary hub?
**Listen for:** Endpoint capacity metadata is ignored by the subject's explicit
exception; normal hub raises an integer parsing error. Default regular capacity
is one; start/end use None. Do not incorrectly “fix” the exception away.
**Probe:** Does an invalid zone value on start get the same exception?

### SYN-A01 — Advanced · mutation
**Ask:** Remove the duplicate-metadata-key guard. Will malformed metadata always
crash, or can it silently produce a plausible map?
**Listen for:** Dictionary assignment overwrites the earlier value, so duplicate
keys can be silently accepted. Last-write-wins is an unintended new grammar.
Use two different max_drones values and assert rejection, not just final value.
**Probe:** Why might all bundled valid maps still pass?

### SYN-A02 — Advanced · grammar change
**Ask:** Support quoted metadata values containing spaces. Which parsing shortcuts
are now insufficient?
**Listen for:** whitespace split and naive comment stripping can split quoted
values or treat embedded # as comments. Define escaping/quotes and tokenize
consistently before record conversion. Add valid and unterminated-quote tests;
consider name/connection grammar separately.
**Probe:** Is adding one regex necessarily enough to define the whole grammar?

### SYN-A03 — Advanced · integer policy
**Ask:** Does accepting int(text) exactly enforce a plain ASCII digit-only grammar?
How would you investigate without assuming the answer?
**Listen for:** Python accepts more lexical forms than many narrow grammars,
including signs and some underscore/Unicode forms. Test actual examples,
consult the required input contract, and tighten only if required. Positive
value checking and lexical format checking are distinct.
**Probe:** What regression tests preserve legitimate negative coordinates?
