# PAR Records whole-map validation and package boundaries

Read: [parser.py](../../../parse/parser.py), [records.py](../../../parse/records.py),
[validation.py](../../../parse/validation.py), [public exports](../../../parse/__init__.py),
[compatibility module](../../../parse/parse_data.py). Evaluation links: Input
files, Error handling, OOP. Tests: test_parser.py and ParserEdgeTests in test_edge_cases.py.

### PAR-E01 — Easy · layers
**Ask:** Which checks belong to one record and which require the whole map?
**Listen for:** Coordinates/type/body syntax can be checked locally; uniqueness,
known endpoints, ordering and duplicate links need relationships. Count/start/end
presence and multiplicity are tracked during assembly. Keeping layers separate
supports useful source errors and typed downstream code.
**Probe:** Where does the first-record-must-be-nb_drones check live?

### PAR-E02 — Easy · resources
**Ask:** What does _read_lines yield, and why use a context manager?
**Listen for:** Original line number plus cleaned meaningful text; blanks and
comments skipped without renumbering remaining source lines. with closes the
file even on errors; generator produces records incrementally.
**Probe:** Are the source line numbers stored in final simulation state?

### PAR-E03 — Easy · duplicate identity
**Ask:** Why must a-b followed by b-a be rejected?
**Listen for:** Connections are undirected; frozenset endpoint keys identify the
same edge. Duplicate definitions could otherwise overwrite capacity/index data.
Error includes current and prior source lines.
**Probe:** Do two hubs at the same coordinates necessarily have duplicate identities?

### PAR-M01 — Medium · dispatch
**Ask:** Trace 'hub: a 1 2 [zone=priority]' through the dispatch table and match statement.
**Listen for:** Prefix chooses a bound record parser; hub parser constructs typed
Hub with REGULAR kind; match Hub(kind=REGULAR) appends it and its source location.
The zone describes traversal behavior; kind describes start/end/regular role.
**Probe:** Why aren't zone and kind interchangeable enums?

### PAR-M02 — Medium · mutation
**Ask:** Remove the checks that endpoints must be defined before a connection.
What bad file becomes newly accepted even if unknown endpoints are still rejected?
**Listen for:** A link followed later by its hub definition passes final known-name
checks but violates ordering. Supply a tiny forward-reference file. Removing
all endpoint checks would additionally risk Graph lookup errors.
**Probe:** Why doesn't just collecting every hub before validating satisfy this rule?

### PAR-M03 — Medium · lifecycle
**Ask:** Can you reuse one InputParser instance after its file contents change?
**Listen for:** parse creates fresh count/hub/connection/local line collections
and reads the file again. It retains path and record dispatcher, not a partial
map. A failed parse should not contaminate a later valid parse.
**Probe:** Propose a test using the same instance and two successive file contents.

### PAR-A01 — Advanced · mutation
**Ask:** Remove duplicate start/end guards but retain duplicate name checks.
Would all duplicate-role files still be rejected?
**Listen for:** Different names for two start records evade duplicate-name
validation. The assembly logic may overwrite the endpoint reference while
retaining inconsistent located records. Role uniqueness is distinct from name
uniqueness; use different names in the regression fixture.
**Probe:** Why is testing only repeated identical start lines insufficient?

### PAR-A02 — Advanced · API compatibility
**Ask:** What is the difference between parse.RecordParser and the historical
RecordParser export in parse.parse_data? Inspect before answering.
**Listen for:** Public parse/__init__.py does not export RecordParser. The actual
class is parse.records.RecordParser; compatibility module aliases RecordFunction
as RecordParser, a callable type alias. Avoid asserting identical constructor
APIs from the compatibility module's name alone.
**Probe:** How would you clarify/deprecate this API without breaking known callers?

### PAR-A03 — Advanced · extension design
**Ask:** Allow connection declarations before hub declarations. What changes,
and what still must be rejected?
**Listen for:** Remove/alter the ordering rule intentionally, retain final endpoint
existence, duplicates, capacities, source locations, and unique required roles.
Update docs and tests to the new grammar. This is an extension beyond current
subject constraints, not a required fix.
**Probe:** Can streaming output of Graph edges remain safe before validation completes?
