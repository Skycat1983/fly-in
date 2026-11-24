# Schedule replay validation — 2026-11-04

## Goal and decision

Check generated movement output using a separate implementation of the
rules. `ScheduleValidator` reads only a parsed `MapDefinition` and the lines
that would be printed. It does not use `Simulator`, `MoveProposal`, or their
state updates.

For each turn it:

1. Parses each `D<ID>-<hub or connection>` token and rejects duplicate or
   unknown drone IDs.
2. Reconstructs moves from the turn-start positions, including a drone's
   mandatory next-turn arrival after entering a restricted connection.
3. Counts connection use during that turn and hub occupancy after all moves;
   it checks each against map capacities. It also rejects more pending
   restricted arrivals than a hub can hold.
4. Commits the reconstructed positions, then checks that every drone is at
   the end when output stops.

The checker permits simultaneous departure and arrival at a hub. It counts
both entering and arriving from transit as connection use during a turn.

## Evidence and limit

The generated schedules for all ten supplied maps passed replay. Focused
tests rejected hub overflow, connection overflow, delayed restricted arrival,
skipped restricted transit, and incomplete delivery. All 41 tests and lint
pass. The checker verifies validity; it does not prove the schedule has the
fewest possible turns.

## Next

Record validated turn counts against the subject targets, then improve route
choice only where evidence shows avoidable delay. Add the required priority
preference and colored visual feedback as separate milestones.
