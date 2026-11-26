# OOP Objects models and type contracts

Read: [models.py](../../../parse/models.py), [simulator.py](../../../simulator.py),
[learning 03](../../learning/03-objects-and-types.md). Evaluation links: OOP,
Type safety, Code quality. The goal is to explain ownership and boundaries,
not to recite class names or claim every function must become a class.

### OOP-E01 — Easy · state ownership
**Ask:** What state belongs to one Drone, and what can several drones share?
**Listen for:** ID, location, route index and pending destination are per drone;
Graph and parsed map describe shared topology. Simulator owns fleet operation
and route assignment mapping. A drone uses a graph; it is not a subclass of Graph.
**Probe:** Why must two trial simulations create fresh drone state?

### OOP-E02 — Easy · dataclasses
**Ask:** What does dataclass(frozen=True) buy us for Hub and MoveProposal?
**Listen for:** Generated initialization/equality/representation and protection
against ordinary field reassignment. It does not recursively freeze nested
objects; a proposal references a mutable Drone, metadata contains dictionaries.
**Probe:** Does freezing a proposal prevent apply_move from updating its Drone?

### OOP-E03 — Easy · enum and optional values
**Ask:** Why use ZoneKind and what does None mean for max_drones?
**Listen for:** Enum names a finite valid set and conversion rejects unknown
zone strings. None signifies unlimited endpoint capacity, not zero; None in
in_transit_to has a different domain meaning: no pending destination.
**Probe:** Why must capacity checks use is not None rather than a numeric default?

### OOP-M01 — Medium · defaults
**Ask:** Explain field(default_factory=dict) in metadata and the risk it avoids.
**Listen for:** Each instance receives a fresh dictionary. A shared mutable
default would allow unrelated objects to affect one another; modern dataclasses
also reject common unhashable defaults. Do not assume a mutable default example
would always silently construct successfully.
**Probe:** Design a test creating two metadata values and modifying only one extra field.

### OOP-M02 — Medium · runtime versus static checks
**Ask:** Mypy accepts location: Hub | Connection. Why does code still need isinstance?
**Listen for:** The annotation permits two alternatives; runtime narrowing
selects attributes/behavior valid for the actual value. Mypy reasons about
branches but does not validate external files or enforce annotations at runtime.
**Probe:** What error might accessing location.metadata.zone on a Connection cause?

### OOP-M03 — Medium · mutation
**Ask:** If we remove @property from MoveProposal.output_name but leave callers
unchanged, what will they receive?
**Listen for:** Access returns a bound method rather than its computed string.
Formatting could stringify a method, violating output syntax; static checking
may expose a mismatch. Calling output_name() would be a necessary caller change.
**Probe:** Contrast this with removing @staticmethod from _movement_cost.

### OOP-A01 — Advanced · design critique
**Ask:** Defend the use of small module-level parser helpers under an OOP design.
What would make those helpers a design problem?
**Listen for:** Core responsibilities/state are encapsulated in classes;
stateless transformations can be cohesive helpers. Problems include leaked
mutable global state or bypassing class invariants. A literal rubric reading
still needs discussion; don't equate class quantity with good encapsulation.
**Probe:** Identify appropriate existing inheritance without inventing unnecessary hierarchies.

### OOP-A02 — Advanced · change design
**Ask:** If hub capacity changes while a simulation runs, which “immutable map”
assumptions stop being adequate?
**Listen for:** Need explicit dynamic state/versioning separate from stable
topology, decisions on pending reservations, validator event input, renderer
updates, and trial reproducibility. Frozen types cannot merely be un-frozen
without defining when changes take effect.
**Probe:** What happens if capacity shrinks below already promised arrivals?

### OOP-A03 — Advanced · API contracts
**Ask:** Could a caller build a MapDefinition directly with invalid endpoints or
capacities? Does its type annotation make it valid?
**Listen for:** Yes, dataclasses/types do not establish all domain invariants.
CLI's parser/validator boundary supplies validity. Direct API callers need a
contract, validation factory, or explicit checks. Distinguish trusted internal
fixtures from arbitrary external input.
**Probe:** Where would you place validation without repeating it in every lookup?
